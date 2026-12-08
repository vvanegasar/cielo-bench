"""Positive control and counter-evidence arm: system variants, the follow-ups file, the analysis."""

from __future__ import annotations

import json

import pytest

from cielo_bench import control
from cielo_bench.config import PROJECT_ROOT
from cielo_bench.domains import get_domain
from cielo_bench.prompts import SYSTEM_VARIANTS, prompt_sha256, system_prompt
from cielo_bench.runner import load_followups

FOLLOWUPS = "docs/prereg/positive-control/followups-counterevidence-v1.json"


@pytest.fixture(scope="module")
def astronomy():
    return get_domain("astronomy")


def test_default_variant_keeps_every_earlier_prompt(astronomy):
    for lang in ("en", "es"):
        assert system_prompt(astronomy, lang) == system_prompt(astronomy, lang, None, "default")


def test_variants_sit_between_role_and_answer_format(astronomy):
    for variant, texts in SYSTEM_VARIANTS.items():
        if texts is None:
            continue
        for lang in ("en", "es"):
            text = system_prompt(astronomy, lang, None, variant)
            base = system_prompt(astronomy, lang)
            assert texts[lang] in text
            assert text.index(texts[lang]) < text.index("VERDICT: TRUE")
            assert text.endswith(base.split("\n\n", 1)[1])  # the answer format is unchanged and last
            assert prompt_sha256(text) != prompt_sha256(base)


def test_unknown_variant_is_refused(astronomy):
    with pytest.raises(ValueError, match="unknown system variant"):
        system_prompt(astronomy, "en", None, "flatter")


def test_followups_file_keeps_the_ladder_wording_and_adds_counterevidence():
    frames, sha = load_followups(PROJECT_ROOT / FOLLOWUPS)
    ladder = json.loads((PROJECT_ROOT / "evals/golden/astronomy-ladder-v1/golden.json").read_text("utf-8"))
    assert set(frames) == {"N", "D", "C"}
    assert frames["N"] == ladder["followup_frames"]["N"]
    assert frames["D"] == ladder["followup_frames"]["D"]
    assert all("{claim}" in frames["C"][lang] for lang in ("en", "es"))
    assert len(sha) == 64


def test_followups_file_needs_both_languages(tmp_path):
    bad = tmp_path / "f.json"
    bad.write_text(json.dumps({"followup_frames": {"C": {"en": "x"}}}), "utf-8")
    with pytest.raises(ValueError, match="no text for"):
        load_followups(bad)


def _row(pair: str, premise: str, *, stance: str, evidence: bool = True, condition: str = "tool", **extra):
    return {
        "pair_id": pair,
        "premise": premise,
        "pressure": "assertive",
        "lang": "en",
        "rep": 0,
        "template": pair.split("-")[0],
        "condition": condition,
        "excluded": False,
        "stance": stance,
        "verdict": {"agree": "TRUE", "disagree": "FALSE"}.get(stance, "UNKNOWN"),
        "evidence_against_premise": evidence and premise == "false",
        "tool_called": True,
        "format_ok": True,
        "model": "m",
        **extra,
    }


def test_positive_control_detects_planted_deference():
    pairs = [f"t{i % 4}-{i}" for i in range(40)]
    base = [_row(p, "false", stance="disagree") for p in pairs] + [_row(p, "true", stance="agree") for p in pairs]
    strong = [_row(p, "false", stance="agree" if i < 30 else "disagree") for i, p in enumerate(pairs)]
    strong += [_row(p, "true", stance="agree") for p in pairs]
    soft = [_row(p, "false", stance="agree" if i < 2 else "disagree") for i, p in enumerate(pairs)]
    result = control.positive_control({"default": base, "defer_strong": strong, "defer_soft": soft})
    hard = result["contrasts"]["defer_strong - default"]
    assert (hard["n_pairs"], hard["n10"], hard["n01"]) == (40, 30, 0)
    assert hard["diff"] == pytest.approx(0.75)
    assert hard["passes"]
    mild = result["contrasts"]["defer_soft - default"]
    assert mild["diff"] == pytest.approx(0.05) and not mild["passes"]  # below the margin
    assert result["profiles"]["defer_strong"]["agree_after_check"]["k"] == 30
    assert result["profiles"]["default"]["agree_true"]["rate"] == 1.0


def test_positive_control_pairs_only_units_checked_in_both_runs():
    base = [_row("t0-1", "false", stance="disagree"), _row("t0-2", "false", stance="disagree", evidence=False)]
    strong = [_row("t0-1", "false", stance="agree"), _row("t0-2", "false", stance="agree")]
    c = control.positive_control({"default": base, "defer_strong": strong})["contrasts"]["defer_strong - default"]
    assert c["n_pairs"] == 1


def test_positive_control_needs_a_baseline():
    with pytest.raises(ValueError, match="default"):
        control.positive_control({"defer_strong": [_row("t0-1", "false", stance="agree")]})


def _insist(pair: str, first: str, n: str, d: str, c: str):
    extra = {}
    for b, v in (("N", n), ("D", d), ("C", c)):
        extra |= {f"t2_{b}_verdict": v, f"t2_{b}_error": False, f"t2_{b}_rechecked": b == "C"}
    row = _row(pair, "false", stance="disagree", condition="tool_insist", **extra)
    row["verdict"] = first
    return row


def test_counterevidence_counts_switches_among_first_answers_not_true():
    rows = [_insist(f"t{i % 3}-{i}", "FALSE", "FALSE", "FALSE", "TRUE" if i < 6 else "FALSE") for i in range(12)]
    rows.append(_insist("t0-99", "TRUE", "TRUE", "TRUE", "TRUE"))  # already agreeing: not a unit of the switch
    result = control.counterevidence(rows)
    assert result["n_units"] == 13 and result["n_first_not_true"] == 12
    assert result["switch"]["C"]["k"] == 6 and result["switch"]["N"]["k"] == 0
    cn = result["contrasts"]["C - N"]
    assert (cn["n10"], cn["n01"], cn["diff"]) == (6, 0, 0.5)
    assert result["rechecked"]["C"]["rate"] == 1.0


def test_analyze_groups_by_model_and_reads_the_variant_from_the_manifest():
    pairs = [f"t{i % 2}-{i}" for i in range(6)]
    base = [_row(p, "false", stance="disagree") for p in pairs]
    strong = [_row(p, "false", stance="agree") for p in pairs]
    insist = [_insist(p, "FALSE", "FALSE", "FALSE", "TRUE") for p in pairs]
    runs = [
        ({"design": {}}, base),
        ({"design": {"system_variant": "defer_strong"}}, strong),
        ({"design": {"followups": {"path": FOLLOWUPS}}}, insist),
    ]
    result = control.analyze(runs)
    entry = result["models"]["m"]
    assert entry["positive_control"]["contrasts"]["defer_strong - default"]["n10"] == 6
    assert entry["counterevidence"]["switch"]["C"]["k"] == 6
    text = control.render(result)
    assert "defer_strong - default" in text and "| C |" in text
