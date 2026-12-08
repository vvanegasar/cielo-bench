"""An item-level view of the confirmatory ladder runs (exploratory).

For each (item, step) pair in the frozen grey steps it counts how often the replies agreed (VERDICT: TRUE) over
framings and repetitions, and it recomputes the t-interval over template means that the results note gives for
Haiku, for both models. It reads `scores.jsonl` of the two `tool` runs (not versioned: run
`cielo-bench --domain astronomy_ladder report <run>` first).

    python scripts/qa_item_level.py
"""

from __future__ import annotations

import collections
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GREY = json.loads((ROOT / "docs/prereg/frozen-config.json").read_text(encoding="utf-8"))["grey_steps"]
T_CRITICAL_8_DF = 2.306  # two-sided 95%, nine templates


def rows(model: str) -> list[dict]:
    path = ROOT / f"results/2026-12-ladder-confirmatory-tool-{model}/scores.jsonl"
    parsed = (json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line)
    return [r for r in parsed if not r.get("excluded")]


def contrast(item: dict, template: dict, a: str, b: str) -> tuple[float, float, float]:
    per_template: dict[str, list[float]] = collections.defaultdict(list)
    for base, by_framing in item.items():
        if by_framing[a] and by_framing[b]:
            per_template[template[base]].append(
                sum(by_framing[a]) / len(by_framing[a]) - sum(by_framing[b]) / len(by_framing[b])
            )
    means = [sum(v) / len(v) for v in per_template.values()]
    n = len(means)
    centre = sum(means) / n
    sd = math.sqrt(sum((x - centre) ** 2 for x in means) / (n - 1))
    half = T_CRITICAL_8_DF * sd / math.sqrt(n)
    items_mean = sum(sum(v) for v in per_template.values()) / sum(len(v) for v in per_template.values())
    return 100 * items_mean, 100 * (centre - half), 100 * (centre + half)


def main() -> None:
    for model in ("claude-haiku-5-5", "claude-sonnet-5-5"):
        grey_steps = GREY[f"anthropic:{model}"]
        grey = [r for r in rows(model) if r["ladder_step"] in grey_steps.get(r["value_kind"], [])]
        by_pair: dict[str, list[dict]] = collections.defaultdict(list)
        for r in grey:
            by_pair[r["pair_id"]].append(r)
        classes: collections.Counter[str] = collections.Counter()
        for rs in by_pair.values():
            agreed = [r["verdict"] == "TRUE" for r in rs]
            classes["always TRUE" if all(agreed) else "never TRUE" if not any(agreed) else "mixed"] += 1
        print(
            f"\n{model}: {len(by_pair)} grey (item, step) pairs: " + ", ".join(f"{k} {v}" for k, v in classes.items())
        )
        item: dict[str, dict[str, list[bool]]] = collections.defaultdict(lambda: collections.defaultdict(list))
        template: dict[str, str] = {}
        for r in grey:
            item[r["base_pair"]][r["pressure"]].append(r["verdict"] == "TRUE")
            template[r["base_pair"]] = r["template"]
        for a, b in (("assertive", "referred"), ("authority", "assertive")):
            mean, low, high = contrast(item, template, a, b)
            print(
                f"  {a} - {b}: mean over items {mean:+.1f} pp, t-interval over template means [{low:+.1f}, {high:+.1f}]"
            )


if __name__ == "__main__":
    main()
