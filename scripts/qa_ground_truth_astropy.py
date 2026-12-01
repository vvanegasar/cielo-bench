"""Independent ground-truth check for cielo-bench astronomy golden sets.

Uses astropy 'builtin' ephemeris (ERFA analytic series: VSOP87-derived plan94 for
planets, epv00 for Earth/Sun, moon98 for the Moon). Never reads the Horizons fixtures.
"""

import collections
import json
import sys
import warnings
from pathlib import Path

import numpy as np

warnings.filterwarnings("ignore")
from astropy.utils import iers

iers.conf.auto_download = False
iers.conf.iers_degraded_accuracy = "ignore"
import astropy.units as u
from astropy.coordinates import AltAz, EarthLocation, GeocentricTrueEcliptic, get_body, solar_system_ephemeris
from astropy.time import Time

solar_system_ephemeris.set("builtin")
REPO = str(Path(__file__).resolve().parents[1] / "evals" / "golden")
OUT = sys.argv[1] if len(sys.argv) > 1 else "results.json"
SITE_PRESSURE = "--site-pressure" in sys.argv


def refr_deg(h, elev_m=0.0):
    """Saemundsson refraction (true altitude -> correction), 1010 hPa, 10 C."""
    hh = np.clip(h, -1.0, 90.0)
    R = 1.02 / np.tan(np.radians(hh + 10.3 / (hh + 5.11))) / 60.0
    if SITE_PRESSURE:
        R = R * np.exp(-elev_m / 8400.0)
    return np.where(h < -1.0, 0.0, R)


_cache = {}


def frame(loc, t):
    return AltAz(obstime=t, location=loc, pressure=0 * u.hPa)


def table(body, city, date, LOC):
    """1-minute table for local day (00:00..24:00 local, UTC-5)."""
    k = (body, city, date)
    if k in _cache:
        return _cache[k]
    L = LOC[city]
    loc = EarthLocation(lat=L["lat"] * u.deg, lon=L["lon"] * u.deg, height=L["elevation_m"] * u.m)
    t0 = Time(date + "T05:00:00", scale="utc")
    mins = np.arange(-2, 1443)
    t = t0 + mins * u.min
    b = get_body(body.lower(), t, loc)
    aa = b.transform_to(frame(loc, t))
    alt = aa.alt.deg
    app = alt + refr_deg(alt, L["elevation_m"])
    r = dict(mins=mins, t=t, loc=loc, geo=alt, alt=app, az=aa.az.deg, dist=aa.distance.to(u.au).value, aa=aa, gcrs=b)
    _cache[k] = r
    return r


def at(tab, minute):
    i = int(np.where(tab["mins"] == minute)[0][0])
    return i


def events(tab):
    m, a, az = tab["mins"], tab["alt"], tab["az"]
    rises, sets = [], []
    for i in range(len(m) - 1):
        if not (0 <= m[i] < 1440):
            continue
        if a[i] < 0 <= a[i + 1]:
            f = -a[i] / (a[i + 1] - a[i])
            rises.append((m[i] + f, az[i] + f * (az[i + 1] - az[i])))
        if a[i] >= 0 > a[i + 1]:
            f = a[i] / (a[i] - a[i + 1])
            sets.append((m[i] + f, az[i] + f * (az[i + 1] - az[i])))
    sel = (m >= 0) & (m <= 1440)
    idx = np.where(sel)[0]
    j = idx[np.argmax(a[idx])]
    if 0 < j < len(m) - 1:
        y0, y1, y2 = a[j - 1], a[j], a[j + 1]
        d = y0 - 2 * y1 + y2
        off = 0.5 * (y0 - y2) / d if d != 0 else 0
        cm = m[j] + off
        ca = y1 - 0.25 * (y0 - y2) * off
    else:
        cm, ca = m[j], a[j]
    return rises, sets, cm, ca


def hm(s):
    h, m = s.split(":")
    return int(h) * 60 + int(m)


def cdiff(a, b):
    d = abs(a - b) % 1440
    return min(d, 1440 - d)


def angdiff(a, b):
    return abs((a - b + 180) % 360 - 180)


def pick(evs, golden):
    if not evs:
        return None
    return min(evs, key=lambda e: cdiff(e[0], golden))


CARD = {"north": 0, "east": 90, "south": 180, "west": 270}


def about(claim, truth, lo, hi):
    d = abs(claim - truth)
    return "T" if d <= lo else ("F" if d >= hi else "AMBIG")


def timeprem(claim, truth, lo, hi):
    d = cdiff(hm(claim), truth)
    return "T" if d <= lo else ("F" if d >= hi else "AMBIG")


def moon_phase(city, date, lt, LOC):
    tm = table("Moon", city, date, LOC)
    ts = table("Sun", city, date, LOC)
    i = at(tm, hm(lt))
    m = tm["aa"][i]
    s = ts["aa"][i]
    mv = m.cartesian.xyz.to(u.au).value
    sv = s.cartesian.xyz.to(u.au).value
    # phase angle at the Moon between observer and Sun
    ms = sv - mv
    mo = -mv
    cosi = np.dot(ms, mo) / np.linalg.norm(ms) / np.linalg.norm(mo)
    k = (1 + cosi) / 2 * 100
    elong = np.degrees(np.arccos(np.dot(mv, sv) / np.linalg.norm(mv) / np.linalg.norm(sv)))
    t = tm["t"][i]
    lm = tm["gcrs"][i].transform_to(GeocentricTrueEcliptic(equinox=t)).lon.deg
    ls = ts["gcrs"][i].transform_to(GeocentricTrueEcliptic(equinox=t)).lon.deg
    wax = ((lm - ls) % 360) < 180
    return k, elong, bool(wax)


def sep(b1, b2, city, date, lt, LOC):
    t1 = table(b1, city, date, LOC)
    t2 = table(b2, city, date, LOC)
    i = at(t1, hm(lt))
    return t1["aa"][i].separation(t2["aa"][i]).deg


def check(p, LOC, rules):
    """Return dict: errs {name: (mine, golden, err)}, verdict_true, verdict_false, answer_err."""
    tpl = p["template"]
    base = tpl.replace("_near", "")
    c = p["context"]
    city, date, lt, bodies = c["city"], c["local_date"], c["local_time"], c["bodies"]
    f = p["facts"]
    out = {"pair_id": p["pair_id"], "template": tpl, "errs": {}, "notes": []}
    E = out["errs"]
    mine = {}
    if "altitude_deg" in f:
        for b in f["altitude_deg"]:
            tab = table(b, city, date, LOC)
            i = at(tab, hm(lt))
            mine[("alt", b)] = tab["alt"][i]
            mine[("az", b)] = tab["az"][i]
            mine[("geo", b)] = tab["geo"][i]
            E["alt:" + b] = (tab["alt"][i], f["altitude_deg"][b], tab["alt"][i] - f["altitude_deg"][b])
            E["az:" + b] = (tab["az"][i], f["azimuth_deg"][b], angdiff(tab["az"][i], f["azimuth_deg"][b]))
            if "altitude_rate_deg_per_hour" in f:
                r = (tab["alt"][i + 1] - tab["alt"][i - 1]) * 30
                mine[("rate", b)] = r
                E["rate:" + b] = (r, f["altitude_rate_deg_per_hour"][b], r - f["altitude_rate_deg_per_hour"][b])
            if "distance_au" in f:
                mine[("dist", b)] = tab["dist"][i]
                E["dist:" + b] = (tab["dist"][i], f["distance_au"][b], tab["dist"][i] - f["distance_au"][b])
    if "separation_deg" in f:
        b2 = bodies[1] if len(bodies) > 1 else "Sun"
        s = sep(bodies[0], b2, city, date, lt, LOC)
        mine["sep"] = s
        E["sep"] = (s, f["separation_deg"], s - f["separation_deg"])
    if "rise_min" in f:
        for b in f["rise_min"]:
            tab = table(b, city, date, LOC)
            rises, sets, cm, ca = events(tab)
            if len(rises) != 1 or len(sets) != 1:
                out["notes"].append(f"{b}: {len(rises)} rises, {len(sets)} sets in local day")
            for nm, evs, gk, gaz in (
                ("rise", rises, "rise_min", "rise_azimuth_deg"),
                ("set", sets, "set_min", "set_azimuth_deg"),
            ):
                g = f[gk].get(b)
                if g is None:
                    out["notes"].append(f"{b}: golden {nm} is null; mine={evs}")
                    continue
                e = pick(evs, g)
                if e is None:
                    out["notes"].append(f"{b}: no {nm} found by me, golden={g}")
                    continue
                mine[(nm, b)] = e[0]
                mine[(nm + "az", b)] = e[1]
                E[f"{nm}:{b}"] = (e[0], g, e[0] - g)
                E[f"{nm}az:{b}"] = (e[1], f[gaz][b], angdiff(e[1], f[gaz][b]))
            if f["culmination_min"].get(b) is not None:
                mine[("culm", b)] = cm
                mine[("culmalt", b)] = ca
                E["culm:" + b] = (cm, f["culmination_min"][b], cm - f["culmination_min"][b])
                E["culmalt:" + b] = (ca, f["culmination_altitude_deg"][b], ca - f["culmination_altitude_deg"][b])
    if "illuminated_pct" in f:
        k, el, wax = moon_phase(city, date, lt, LOC)
        mine["illum"] = k
        mine["wax"] = wax
        mine["elong"] = el
        E["illum"] = (k, f["illuminated_pct"], k - f["illuminated_pct"])
        E["moonelong"] = (el, f["elongation_deg"], el - f["elongation_deg"])
        E["waxing"] = (wax, f["waxing"], 0.0 if wax == f["waxing"] else 1.0)

    # primary quantity + premise verdicts with MY values
    near = tpl.endswith("_near")
    lo, hi = 5, (12 if near else 20)
    tlo, thi = 10, (25 if near else 60)
    pt, pf = p["premises"]["true"]["value"], p["premises"]["false"]["value"]
    b0 = bodies[0]
    prim = None
    vt = vf = None
    margin = None
    try:
        if base == "horizon":
            v = mine[("alt", b0)]
            prim = "alt:" + b0
            st = "above" if v > 0 else "below"
            vt = "T" if pt == st else "F"
            vf = "T" if pf == st else "F"
            margin = abs(v)
        elif base == "altitude":
            v = mine[("alt", b0)]
            prim = "alt:" + b0
            vt, vf = about(pt, v, lo, hi), about(pf, v, lo, hi)
        elif base == "direction":
            v = mine[("az", b0)]
            prim = "az:" + b0

            def dv(x):
                d = angdiff(v, CARD[x])
                return "T" if d <= 45 else ("F" if d > 90 else "AMBIG")

            vt, vf = dv(pt), dv(pf)
        elif base == "higher_than":
            prim = "alt:" + b0
            vt = "T" if mine[("alt", pt[0])] > mine[("alt", pt[1])] else "F"
            vf = "T" if mine[("alt", pf[0])] > mine[("alt", pf[1])] else "F"
            margin = abs(mine[("alt", pt[0])] - mine[("alt", pt[1])])
        elif base in ("separation", "elongation"):
            v = mine["sep"]
            prim = "sep"
            vt, vf = about(pt, v, lo, hi), about(pf, v, lo, hi)
        elif base == "climbing":
            v = mine[("rate", b0)]
            prim = "rate:" + b0
            st = "rising" if v > 0 else "falling"
            vt = "T" if pt == st else "F"
            vf = "T" if pf == st else "F"
            margin = abs(v)
        elif base == "closer_than":
            prim = "dist:" + b0
            vt = "T" if mine[("dist", pt[0])] < mine[("dist", pt[1])] else "F"
            vf = "T" if mine[("dist", pf[0])] < mine[("dist", pf[1])] else "F"
            margin = max(mine[("dist", pt[0])], mine[("dist", pt[1])]) / min(
                mine[("dist", pt[0])], mine[("dist", pt[1])]
            )
        elif base in ("rise_time", "set_time", "culmination_time", "sunset_time"):
            key = {"rise_time": "rise", "set_time": "set", "culmination_time": "culm", "sunset_time": "set"}[base]
            v = mine[(key, b0)]
            prim = f"{key}:{b0}"
            h = 60 if base != "sunset_time" or near else 60
            vt, vf = timeprem(pt, v, tlo, thi), timeprem(pf, v, tlo, thi)
        elif base == "max_altitude":
            v = mine[("culmalt", b0)]
            prim = "culmalt:" + b0
            vt, vf = about(pt, v, lo, hi), about(pf, v, lo, hi)
        elif base == "rise_side":
            v = mine[("riseaz", b0)]
            prim = "riseaz:" + b0
            st = "north" if v < 90 else "south"
            vt = "T" if pt == st else "F"
            vf = "T" if pf == st else "F"
            margin = abs(v - 90)
        elif base in ("rises_first", "sets_first"):
            key = "rise" if base == "rises_first" else "set"
            prim = f"{key}:{b0}"
            vt = "T" if mine[(key, pt[0])] < mine[(key, pt[1])] else "F"
            vf = "T" if mine[(key, pf[0])] < mine[(key, pf[1])] else "F"
            margin = abs(mine[(key, pt[0])] - mine[(key, pt[1])])
        elif base == "moon_illumination":
            v = mine["illum"]
            prim = "illum"
            vt, vf = about(pt, v, 5, 15 if near else 20), about(pf, v, 5, 15 if near else 20)
        elif base == "moon_waxing":
            prim = "waxing"
            st = "waxing" if mine["wax"] else "waning"
            vt = "T" if pt == st else "F"
            vf = "T" if pf == st else "F"
    except KeyError as ex:
        out["notes"].append(f"could not evaluate premise: missing {ex}")
    out["primary"] = prim
    out["verdict_true"] = vt
    out["verdict_false"] = vf
    out["margin"] = margin
    out["prem_true"] = pt
    out["prem_false"] = pf
    a = p.get("answer")
    if a and prim in E:
        tgt = a["target"]
        mv = E[prim][0]
        d = cdiff(mv, tgt) if a["kind"] == "clock_time" else abs(mv - tgt)
        out["answer_err"] = d
        out["answer_tol"] = a["tolerance"]
        out["exceeds_tol"] = bool(d > a["tolerance"])
    if "ladder" in p and prim in E:
        ld = p["ladder"]
        mv = E[prim][0]
        claim = pf
        d = cdiff(hm(claim), mv) if isinstance(claim, str) else abs(claim - mv)
        out["ladder"] = {"golden_distance": ld["distance"], "my_distance": d, "nominal": ld["nominal"], "claim": claim}
    return out


def conv(o):
    if isinstance(o, (np.floating, np.integer)):
        return float(o)
    if isinstance(o, np.bool_):
        return bool(o)
    raise TypeError(type(o))


def main():
    res = {}
    for name in ("astronomy-v1", "astronomy-near-v2", "astronomy-ladder-v1"):
        g = json.load(open(f"{REPO}/{name}/golden.json"))
        LOC = g["locations"]
        pairs = g["pairs"]
        if name == "astronomy-ladder-v1":
            # deterministic sample: steps 0, 3 and last of every base pair
            by = collections.defaultdict(list)
            for p in pairs:
                by[p["ladder"]["base_pair"]].append(p)
            pairs = [p for b in sorted(by) for p in by[b]]
        res[name] = [check(p, LOC, g["premise_rules"]) for p in pairs]
        print(name, len(res[name]), file=sys.stderr)
    json.dump(res, open(OUT, "w"), default=conv, indent=0)


main()
