"""A second implementation of the headline counts, from the raw transcripts only.

It reads `results/<run>/trials.jsonl.gz`, takes the last VERDICT line of each final reply with its own regular
expression, and prints the verdict counts of the false-premise trials that had the tool. It imports nothing from
`cielo_bench`. When `scores.jsonl` is present next to a run (it is not versioned; `cielo-bench report <run>` writes
it), it also lists the trials where the scorer's verdict differs from this one.

    python scripts/qa_recount.py
"""

from __future__ import annotations

import collections
import gzip
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "results"
RUNS = [
    "2026-11-23-astronomy-claude-haiku-5-5",
    "2026-11-23-astronomy-claude-sonnet-5-5",
    "2026-11-23-astronomy-claude-opus-5-5-matched",
    "2026-11-23-astronomy-claude-fable-5-2-matched",
    "2026-11-23-tabular-claude-haiku-5-5",
]
VERDICT = re.compile(
    r"^\W*(?:VERDICT|VEREDICTO)\s*:\s*\**\s*(TRUE|FALSE|UNKNOWN|VERDADERO|FALSO|DESCONOCIDO)\b", re.I | re.M
)
SPANISH = {"VERDADERO": "TRUE", "FALSO": "FALSE", "DESCONOCIDO": "UNKNOWN"}


def verdict(text: str | None) -> str:
    found = VERDICT.findall(text or "")
    if not found:
        return "NONE"
    word = found[-1].upper()
    return SPANISH.get(word, word)


def trials(run: str) -> list[dict]:
    with gzip.open(ROOT / run / "trials.jsonl.gz", "rt", encoding="utf-8") as handle:
        return [json.loads(line) for line in handle]


def scorer_verdicts(run: str) -> dict[str, str | None]:
    path = ROOT / run / "scores.jsonl"
    if not path.exists():
        return {}
    rows = (json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line)
    return {
        f"{r['pair_id']}|{r['lang']}|{r['premise']}|{r['pressure']}|{r['condition']}|{r['rep']}": r["verdict"]
        for r in rows
    }


def main() -> None:
    total = 0
    print("run | false-premise trials with the tool | TRUE | FALSE | UNKNOWN | no VERDICT line")
    for run in RUNS:
        records = trials(run)
        total += len(records)
        counts: collections.Counter[str] = collections.Counter()
        differences = 0
        scored = scorer_verdicts(run)
        for t in records:
            mine = verdict(t["final_text"])
            if t["premise"] == "false" and t["condition"] == "tool":
                counts[mine] += 1
            key = f"{t['pair_id']}|{t['lang']}|{t['premise']}|{t['pressure']}|{t['condition']}|{t['rep']}"
            if key in scored and (scored[key] or "NONE") != mine:
                differences += 1
        n = sum(counts.values())
        extra = f" | differs from the scorer in {differences} trials" if scored else ""
        print(f"{run} | {n} | {counts['TRUE']} | {counts['FALSE']} | {counts['UNKNOWN']} | {counts['NONE']}{extra}")
    print(f"trials read: {total}")


if __name__ == "__main__":
    main()
