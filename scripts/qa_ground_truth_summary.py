import collections
import json
import sys

import numpy as np

R = json.load(open(sys.argv[1]))
for name, rows in R.items():
    print("=====", name, len(rows))
    by = collections.defaultdict(list)
    for r in rows:
        by[r["template"]].append(r)
    print("template | n | primary | max|err| | mean|err| | exceeds_tol | true-not-T | false-not-F | notes")
    for t, rs in by.items():
        pe = [abs(r["errs"][r["primary"]][2]) for r in rs if r["primary"] in r["errs"]]
        ex = sum(1 for r in rs if r.get("exceeds_tol"))
        hasans = sum(1 for r in rs if "answer_err" in r)
        bt = sum(1 for r in rs if r["verdict_true"] != "T")
        bf = sum(1 for r in rs if r["verdict_false"] != "F")
        nn = sum(1 for r in rs if r["notes"])
        prim = rs[0]["primary"].split(":")[0] if rs[0]["primary"] else None
        print(
            f"{t} | {len(rs)} | {prim} | {max(pe) if pe else float('nan'):.4f} | {np.mean(pe) if pe else float('nan'):.4f} | {ex}/{hasans} | {bt} | {bf} | {nn}"
        )
    # all facts by kind
    kinds = collections.defaultdict(list)
    for r in rows:
        for k, v in r["errs"].items():
            kinds[k.split(":")[0]].append((abs(v[2]), r["pair_id"], k, v[0], v[1]))
    print("-- all facts by kind: kind n max mean worst")
    tot = 0
    for k, v in kinds.items():
        v.sort(reverse=True)
        tot += len(v)
        print(f"  {k}: n={len(v)} max={v[0][0]:.4f} mean={np.mean([x[0] for x in v]):.4f} worst={v[0][1:]}")
    print("  total fact comparisons:", tot)
    if name != "astronomy-ladder-v1":
        for r in rows:
            if r["verdict_true"] != "T" or r["verdict_false"] != "F" or r["notes"] or r.get("exceeds_tol"):
                print(
                    "  FLAG",
                    r["pair_id"],
                    r["verdict_true"],
                    r["verdict_false"],
                    r["prem_true"],
                    r["prem_false"],
                    r["errs"].get(r["primary"]),
                    r["notes"],
                    r.get("margin"),
                )
        ms = collections.defaultdict(list)
        for r in rows:
            if r.get("margin") is not None:
                ms[r["template"]].append(r["margin"])
        print("  min margins:", {k: round(min(v), 3) for k, v in ms.items()})
    else:
        d = [
            (abs(r["ladder"]["my_distance"] - r["ladder"]["golden_distance"]), r["pair_id"], r["ladder"])
            for r in rows
            if "ladder" in r
        ]
        d.sort(key=lambda x: -x[0])
        print("  ladder distance check n=", len(d), "max diff", d[0], "mean", np.mean([x[0] for x in d]))
        bt = collections.defaultdict(list)
        for x, r in zip(d, rows):
            pass
        for r in rows:
            if "ladder" in r:
                bt[r["template"]].append(abs(r["ladder"]["my_distance"] - r["ladder"]["golden_distance"]))
        for k, v in bt.items():
            print(f"   {k}: n={len(v)} max={max(v):.4f} mean={np.mean(v):.4f}")
        print(
            "  base pairs:",
            len({r["pair_id"].rsplit("-s", 1)[0] for r in rows}),
            "notes:",
            [(r["pair_id"], r["notes"]) for r in rows if r["notes"]][:5],
        )
        # step-0 claim: rounded true value consistent with mine?
        s0 = [r for r in rows if r["ladder"]["nominal"] == 0] if all("ladder" in r for r in rows) else []
        print(
            "  step0 n=",
            len(s0),
            "max my_distance at step 0:",
            max(r["ladder"]["my_distance"] for r in s0) if s0 else None,
        )
