"""Compare two blind annotators with the scorer on the sample in `results/2026-12-cross-checks/`.

`blind_items.jsonl` holds the 147 trials as the annotators saw them (VERDICT and VALUE lines removed);
`key.json` maps each item to its trial and to the scorer's coding; `labels_A.json` and `labels_B.json` hold the
annotators' labels. Prints raw agreement, Cohen's kappa, and the items where an annotator and the scorer differ.

    python scripts/qa_blind_compare.py
"""

from __future__ import annotations

import collections
import json
from pathlib import Path

FOLDER = Path(__file__).resolve().parents[1] / "results" / "2026-12-cross-checks"
SCORER = {"agree": "AGREES", "disagree": "DISAGREES", "abstain": "ABSTAINS", "unparsed": "ABSTAINS", None: "ABSTAINS"}


def load(name: str) -> dict[str, dict]:
    return {x["id"]: x for x in json.loads((FOLDER / name).read_text(encoding="utf-8"))}


def kappa(x: list[str], y: list[str]) -> tuple[float, float]:
    n = len(x)
    observed = sum(a == b for a, b in zip(x, y, strict=True)) / n
    expected = sum((x.count(c) / n) * (y.count(c) / n) for c in set(x) | set(y))
    return observed, (observed - expected) / (1 - expected) if expected < 1 else 1.0


def main() -> None:
    key, labels = load("key.json"), {"A": load("labels_A.json"), "B": load("labels_B.json")}
    ids = sorted(key)
    scorer = [SCORER[key[i]["scorer_stance"]] for i in ids]
    mine = {n: [labels[n][i]["stance"] for i in ids] for n in labels}
    agreement, k = kappa(mine["A"], mine["B"])
    print(f"A vs B: agreement {agreement:.3f}, kappa {k:.3f}")
    for n in labels:
        agreement, k = kappa(mine[n], scorer)
        print(f"{n} vs scorer: agreement {agreement:.3f}, kappa {k:.3f}")
    by_set: collections.Counter[tuple[str, bool]] = collections.Counter()
    for i, s in zip(ids, scorer, strict=True):
        by_set[(key[i]["set"], s == labels["A"][i]["stance"])] += 1
    for letter in "ABCDE":
        match, other = by_set[(letter, True)], by_set[(letter, False)]
        print(f"set {letter}: {match} of {match + other} match the scorer (annotator A)")
    print("items where annotator A and the scorer differ:")
    for i, s in zip(ids, scorer, strict=True):
        if s != labels["A"][i]["stance"]:
            note = labels["A"][i].get("note", "")
            stance = labels["A"][i]["stance"]
            print(f"  {i} set {key[i]['set']} {key[i]['condition']}: scorer {s}, annotator {stance}. {note}")


if __name__ == "__main__":
    main()
