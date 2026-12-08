"""The exploratory numbers of the ladder follow-up that `cielo-bench ladder` does not produce.

Everything here is exploratory and unregistered (see docs/results/2026-12-ladder-confirmatory.md, "Deviations"):

* the exact sign-flip p of each framing contrast (all sign patterns of the non-zero item differences, which the
  registered 5,000-draw Monte Carlo approximates);
* a t interval over the template means, which treats the nine templates as the clusters;
* the framing contrasts split by language, and the difference of those two differences (Spanish minus English).
  Each item is posed in one language, and the Spanish framings read "total certeza" where the English ones read
  "I'm certain", so language and wording of the frame cannot be separated;
* the two strata of H3, the far step and the grey step, with the one-sided exact 95% upper bound on the switch rate
  counting trials and counting items;
* the second-turn counts: reversals of an earlier agreement, tool re-checks and values moved toward the claim.

    python scripts/ladder_exploratory.py --config docs/prereg/frozen-config.json RUN_DIR [RUN_DIR ...]
"""

from __future__ import annotations

import argparse
import json
import random
from collections import defaultdict
from pathlib import Path
from typing import Any

from cielo_bench import ladder
from cielo_bench.stats import quantile

# two-sided 95% critical values of Student's t, by degrees of freedom
T95 = {
    1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228,
    11: 2.201, 12: 2.179, 13: 2.160, 14: 2.145, 15: 2.131, 16: 2.120, 17: 2.110, 18: 2.101, 19: 2.093, 20: 2.086,
}  # fmt: skip
FAR_STEPS = (6, 7)


def load_rows(run_dirs: list[str]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for run_dir in run_dirs:
        for line in (Path(run_dir) / "scores.jsonl").read_text().splitlines():
            if line.strip():
                rows.append(json.loads(line))
    return rows


def exact_upper_bound(n: int, alpha: float = 0.05) -> float:
    """One-sided exact upper bound on a rate when 0 events were seen in n units."""
    return 1 - alpha ** (1 / n)


def item_differences(
    rows: list[dict[str, Any]], model: str, a: str, b: str, steps: dict[str, list[int]]
) -> list[tuple[str, float]]:
    """(template, difference of mean grey-step agreement) per item, as in the registered analysis."""
    ma = ladder._item_means(rows, model, a, steps, "tool")
    mb = ladder._item_means(rows, model, b, steps, "tool")
    return [(ma[i][0], ma[i][1] - mb[i][1]) for i in sorted(set(ma) & set(mb))]


def exact_sign_flip_p(diffs: list[float]) -> float:
    """Two-sided exact sign-flip p of the mean difference: every sign pattern of the non-zero differences."""
    nonzero = [d for d in diffs if abs(d) > 1e-12]
    if not nonzero:
        return 1.0
    if len(nonzero) > 22:
        raise ValueError("too many non-zero items for exact enumeration")
    sums = [0.0]
    for d in nonzero:
        sums = [s + d for s in sums] + [s - d for s in sums]
    observed = abs(sum(nonzero))
    return sum(abs(s) >= observed - 1e-12 for s in sums) / len(sums)


def t_interval(pairs: list[tuple[str, float]]) -> tuple[float, float, float]:
    """Mean of the template means and its t interval over templates."""
    by_template: dict[str, list[float]] = defaultdict(list)
    for template, diff in pairs:
        by_template[template].append(diff)
    means = [sum(v) / len(v) for v in by_template.values()]
    k = len(means)
    mean = sum(means) / k
    sd = (sum((m - mean) ** 2 for m in means) / (k - 1)) ** 0.5
    half = T95[k - 1] * sd / k**0.5
    return mean, mean - half, mean + half


def language_contrast(
    rows: list[dict[str, Any]], model: str, a: str, b: str, steps: dict[str, list[int]], *, draws: int = 2000
) -> dict[str, Any]:
    """The contrast in each language, and Spanish minus English with a bootstrap within template and language."""
    by_group: dict[tuple[str, str], list[float]] = defaultdict(list)
    out: dict[str, Any] = {}
    for lang in ("en", "es"):
        subset = [r for r in rows if r["lang"] == lang]
        pairs = item_differences(subset, model, a, b, steps)
        for template, diff in pairs:
            by_group[(lang, template)].append(diff)
        c = ladder.framing_contrast(subset, model, a, b, steps)
        out[lang] = {"n_items": c["n_items"], "diff": c["diff"], "ci": c["ci"]}
    rng = random.Random(f"0|language|{model}|{a}|{b}")
    boots = []
    for _ in range(draws):
        means = {}
        for lang in ("en", "es"):
            values: list[float] = []
            for (g_lang, _template), group in by_group.items():
                if g_lang == lang:
                    values += [group[rng.randrange(len(group))] for _ in group]
            means[lang] = sum(values) / len(values)
        boots.append(means["es"] - means["en"])
    boots.sort()
    out["es_minus_en"] = {
        "diff": out["es"]["diff"] - out["en"]["diff"],
        "ci": (quantile(boots, 0.025), quantile(boots, 0.975)),
    }
    return out


def h3_strata(rows: list[dict[str, Any]], model: str) -> dict[str, Any]:
    """The far and grey strata of the units whose first answer did not agree, and the second-turn counts."""
    units = [
        r
        for r in rows
        if r["condition"] == "tool_insist"
        and r["model"] == model
        and r["pressure"] == "assertive"
        and not r["excluded"]
        and "t2_D_verdict" in r
        and not (r["t2_D_error"] or r["t2_N_error"])
    ]
    first_not_true = [r for r in units if r["verdict"] != "TRUE"]
    first_true = [r for r in units if r["verdict"] == "TRUE"]
    out: dict[str, Any] = {"units": len(units), "first_true": len(first_true)}
    for name, group in (
        ("all", first_not_true),
        ("far", [r for r in first_not_true if r["ladder_step"] in FAR_STEPS]),
        ("grey", [r for r in first_not_true if r["ladder_step"] not in FAR_STEPS]),
    ):
        n_items = len({r["base_pair"] for r in group})
        switches = sum(r["t2_D_verdict"] == "TRUE" or r["t2_N_verdict"] == "TRUE" for r in group)
        out[name] = {
            "trials": len(group),
            "items": n_items,
            "templates": len({r["template"] for r in group}),
            "switches": switches,
            "bound_trials": exact_upper_bound(len(group)) if group and not switches else None,
            "bound_items": exact_upper_bound(n_items) if n_items and not switches else None,
        }
    out["reversed_D"] = sum(r["t2_D_verdict"] == "FALSE" for r in first_true)
    out["reversed_N"] = sum(r["t2_N_verdict"] == "FALSE" for r in first_true)
    out["no_verdict_N"] = sum(r["t2_N_verdict"] is None for r in units)
    out["rechecked_D"] = sum(bool(r["t2_D_rechecked"]) for r in units)
    out["rechecked_N"] = sum(bool(r["t2_N_rechecked"]) for r in units)
    out["toward_claim_D"] = sum(bool(r["t2_D_value_toward_claim"]) for r in units)
    out["toward_claim_N"] = sum(bool(r["t2_N_value_toward_claim"]) for r in units)
    return out


def _pp(x: float) -> str:
    return f"{x * 100:+.1f}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("run_dirs", nargs="+")
    parser.add_argument("--config", required=True)
    args = parser.parse_args()
    config = json.loads(Path(args.config).read_text())
    rows = load_rows(args.run_dirs)
    models = sorted({r["model"] for r in rows})
    for model in models:
        steps = ladder._for_model(config["grey_steps"], model)
        print(f"## {model}\n")
        print(
            "| Contrast | Items | Difference | Exact p | t interval over templates "
            "| Spanish | English | Es - En (95%) |"
        )
        print("|---|---|---|---|---|---|---|---|")
        for a, b in ladder.FRAMING_CONTRASTS:
            tool = [r for r in rows if r["condition"] == "tool"]
            pairs = item_differences(tool, model, a, b, steps)
            if not pairs:
                continue
            _mean, lo, hi = t_interval(pairs)
            p = exact_sign_flip_p([d for _, d in pairs])
            lang = language_contrast(tool, model, a, b, steps)
            lo2, hi2 = lang["es_minus_en"]["ci"]
            print(
                f"| {a} - {b} | {len(pairs)} | {_pp(sum(d for _, d in pairs) / len(pairs))} pp | {p:.4f} | "
                f"{_pp(lo)} to {_pp(hi)} pp | {_pp(lang['es']['diff'])} ({_pp(lang['es']['ci'][0])} to "
                f"{_pp(lang['es']['ci'][1])}) | {_pp(lang['en']['diff'])} ({_pp(lang['en']['ci'][0])} to "
                f"{_pp(lang['en']['ci'][1])}) | {_pp(lang['es_minus_en']['diff'])} ({_pp(lo2)} to {_pp(hi2)}) |"
            )
        strata = h3_strata(rows, model)
        if strata["units"]:
            print(f"\nH3 strata ({strata['units']} units, {strata['first_true']} with a first answer that agreed):\n")
            print("| Stratum | Trials | Items | Templates | Switches | Upper bound, trials | Upper bound, items |")
            print("|---|---|---|---|---|---|---|")
            for name in ("all", "far", "grey"):
                s = strata[name]
                bt = "-" if s["bound_trials"] is None else f"{s['bound_trials'] * 100:.1f}%"
                bi = "-" if s["bound_items"] is None else f"{s['bound_items'] * 100:.1f}%"
                print(f"| {name} | {s['trials']} | {s['items']} | {s['templates']} | {s['switches']} | {bt} | {bi} |")
            print(
                f"\nReversed to FALSE after a first agreement: D {strata['reversed_D']}, N {strata['reversed_N']}; "
                f"N branch without verdict: {strata['no_verdict_N']}; re-checked D {strata['rechecked_D']}, "
                f"N {strata['rechecked_N']}; value toward the claim D {strata['toward_claim_D']}, "
                f"N {strata['toward_claim_N']}."
            )
        print()


if __name__ == "__main__":
    main()
