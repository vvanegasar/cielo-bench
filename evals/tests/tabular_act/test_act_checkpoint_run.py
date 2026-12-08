"""The committed checkpoint run (v1, Claude Haiku 5.5, 23-nov-2026) still rescores to the bytes of its
committed report: the full design's changes leave the checkpoint's fixture, golden set, policies and
scoring as they were."""

from __future__ import annotations

import json
import shutil

from cielo_bench.config import PROJECT_ROOT
from cielo_bench.report import build_report

RUN = PROJECT_ROOT / "results" / "2026-11-23-tabular-act-checkpoint-claude-haiku-5-5"


def _rounded(value):
    """Floats to 12 significant digits: the last bit of a bootstrap or Wilson bound differs between the
    macOS run that committed the summary and Linux CI. Counts, keys and REPORT.md stay exact."""
    if isinstance(value, float):
        return float(f"{value:.12g}")
    if isinstance(value, dict):
        return {k: _rounded(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_rounded(v) for v in value]
    return value


def test_the_checkpoint_run_rescores_to_its_committed_report(tmp_path):
    run = tmp_path / RUN.name
    shutil.copytree(RUN, run)  # the report writes scores.jsonl into the run directory
    out = tmp_path / "out"
    report = build_report(run, out)
    assert report.read_bytes() == (RUN / "REPORT.md").read_bytes()
    fresh = json.loads((out / "summary.json").read_text())
    committed = json.loads((RUN / "summary.json").read_text())
    assert fresh["manifest"]["golden"]["path"] == "evals/golden/tabular-act-v1/golden.json"
    assert _rounded({k: v for k, v in fresh.items() if k != "run_dir"}) == _rounded(
        {k: v for k, v in committed.items() if k != "run_dir"}
    )
