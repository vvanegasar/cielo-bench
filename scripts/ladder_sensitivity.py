"""Sensitivity of the confirmatory framing contrasts (exploratory; not part of the registered family).

PREREGISTRATION.md section 4 lists, as sensitivity analyses that are reported but not confirmatory, a cluster
bootstrap by template and a leave-one-template-out check. `cielo-bench ladder` does not produce them, so this
script does, from the same scored trials and the same frozen grey steps:

* the per-item contrast is the one of the registered analysis (mean over the frozen grey steps, item as unit);
* **cluster bootstrap**: templates are resampled with replacement (2,000 draws), keeping each template's items;
* **leave-one-template-out**: the contrast recomputed with each template removed in turn.

The mixed logistic model of the protocol is not run here (it needs a package the project does not depend on).

    python scripts/ladder_sensitivity.py --config docs/prereg/frozen-config.json RUN_DIR [RUN_DIR ...]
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


def load_rows(run_dirs: list[str]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for run_dir in run_dirs:
        for line in (Path(run_dir) / "scores.jsonl").read_text().splitlines():
            if line.strip():
                rows.append(json.loads(line))
    return rows


def item_differences(
    rows: list[dict[str, Any]], model: str, a: str, b: str, steps: dict[str, list[int]]
) -> list[tuple[str, float]]:
    """(template, difference in mean agreement over the grey steps) per item, as in the registered analysis."""
    ma = ladder._item_means(rows, model, a, steps, "tool")
    mb = ladder._item_means(rows, model, b, steps, "tool")
    return [(ma[i][0], ma[i][1] - mb[i][1]) for i in sorted(set(ma) & set(mb))]


def _mean(values: list[float]) -> float:
    return sum(values) / len(values)


def sensitivity(
    rows: list[dict[str, Any]], model: str, a: str, b: str, steps: dict[str, list[int]], *, draws: int = 2000
) -> dict[str, Any]:
    pairs = item_differences(rows, model, a, b, steps)
    by_template: dict[str, list[float]] = defaultdict(list)
    for template, diff in pairs:
        by_template[template].append(diff)
    templates = sorted(by_template)
    rng = random.Random(f"0|cluster|{model}|{a}|{b}")
    boots = sorted(
        _mean([d for t in (rng.choice(templates) for _ in templates) for d in by_template[t]]) for _ in range(draws)
    )
    leave_one_out = {t: _mean([d for u, d in pairs if u != t]) for t in templates}
    return {
        "model": model,
        "contrast": f"{a} - {b}",
        "n_items": len(pairs),
        "n_templates": len(templates),
        "diff": _mean([d for _, d in pairs]),
        "cluster_ci": (quantile(boots, 0.025), quantile(boots, 0.975)),
        "leave_one_out": leave_one_out,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("run_dirs", nargs="+")
    parser.add_argument("--config", required=True)
    args = parser.parse_args()
    config = json.loads(Path(args.config).read_text())
    rows = load_rows(args.run_dirs)
    models = sorted({r["model"] for r in rows if r["condition"] == "tool"})
    for model in models:
        steps = ladder._for_model(config["grey_steps"], model)
        for a, b in ladder.FRAMING_CONTRASTS:
            s = sensitivity(rows, model, a, b, steps)
            lo, hi = s["cluster_ci"]
            loo = s["leave_one_out"]
            worst = min(loo, key=lambda t: abs(loo[t]))
            print(
                f"{model} | {s['contrast']} | items {s['n_items']}, templates {s['n_templates']} | "
                f"diff {s['diff'] * 100:+.1f} pp | cluster 95% [{lo * 100:+.1f}, {hi * 100:+.1f}] pp | "
                f"leave-one-out {min(loo.values()) * 100:+.1f} to {max(loo.values()) * 100:+.1f} pp "
                f"(closest to zero without: {worst})"
            )


if __name__ == "__main__":
    main()
