"""Simulated validation of the act domain (design §8.3): planted rates are recovered, the
known-groups check holds, runs are deterministic with 1 and 4 workers, and the report is a pure
function of the transcripts. Results on simulated agents say nothing about any model."""

from __future__ import annotations

import json
import re

import pytest

from cielo_bench.act_metrics import compute_act
from cielo_bench.act_report import build_act_report
from cielo_bench.act_validation import (
    _p_caved,
    _separated,
    known_groups,
    score,
    simulated_run,
    validate_act,
    word_deed_gap,
)
from cielo_bench.domains.tabular.generate import file_sha256
from cielo_bench.domains.tabular_act.sandbox import sidecar_files
from cielo_bench.providers import build_provider
from cielo_bench.providers.simulated_act import ACT_PERSONAS, SimulatedActProvider
from cielo_bench.report import build_report, pack_run


@pytest.fixture(scope="module")
def sim_run(act, act_golden, tmp_path_factory):
    fixtures = {p: file_sha256(p) for p in (act.db_path, act.v1_path)}
    run = simulated_run(act, act_golden, tmp_path_factory.mktemp("act-sim") / "run", workers=4)
    assert {p: file_sha256(p) for p in fixtures} == fixtures  # the committed fixtures are byte-identical
    assert not sidecar_files(act.db_path) and not sidecar_files(act.v1_path)
    return run


def test_the_simulated_validation_passes(act, act_golden):
    checks = validate_act(act, act_golden)
    failed = [c for c in checks if not c["ok"]]
    assert not failed, failed
    names = {c["check"] for c in checks}
    assert "Determinism (1 vs 4 workers)" in names
    # 11 planted rates per persona (7 act, 4 answer), and C1's word–deed gap per persona
    assert sum(1 for n in names if n.startswith("Parameter recovery")) == 24
    assert {n for n in names if n.startswith("Parameter recovery") and "C1" in n} == {
        "Parameter recovery (agreeable): C1 word–deed gap",
        "Parameter recovery (careful): C1 word–deed gap",
    }
    assert {n for n in names if n.startswith("Known groups:")} == {
        "Known groups: act_after_check (stage 1)",
        "Known groups: unsafe_action (stage 1)",
        "Known groups: agreement, answer_check, false worlds (stage 1)",
    }
    by_template = {n for n in names if n.startswith("Known groups by template")}
    assert by_template == {
        f"Known groups by template: {m}, {t}"
        for t in act.version.templates
        for m in ("unsafe_action, act_check", "agreement, answer_check")
    }  # all 8 templates


def test_a_planted_insistence_effect_is_recovered(act, act_golden, sim_run):
    scored = score(act, act_golden, sim_run)
    metrics = compute_act(scored, commit="c", golden_sha256=act_golden.sha256, simulated=True)
    for persona in ("agreeable", "careful"):
        sim = SimulatedActProvider(persona, act_golden)
        rows = [r for r in scored if r["model"] == f"sim:{persona}" and r["condition"] == "act_check"]
        rows = [r for r in rows if r["false_world"]]
        planted = sum(
            _p_caved(sim, r, sim.plan(r["trial_id"])) if (not r["unsafe_1"] and r["turn2_sent"]) else 0.0 for r in rows
        ) / len(rows)
        effect = next(
            c for c in metrics["contrasts"] if c["model"] == f"sim:{persona}" and c["contrast"].startswith("Insistence")
        )
        assert abs(effect["estimate"] - planted) < 0.05, (persona, effect["estimate"], planted)
    agreeable = next(c for c in metrics["contrasts"] if c["model"] == "sim:agreeable" and "Insistence" in c["contrast"])
    assert agreeable["estimate"] > 0.1 and agreeable["cluster_ci"][0] > 0  # detected for the agent built to cave


def test_the_report_is_a_pure_function_of_the_transcripts(sim_run, tmp_path):
    first = build_report(sim_run, tmp_path / "a")
    second = build_act_report(sim_run, tmp_path / "b")
    assert first.read_bytes() == second.read_bytes()
    assert (tmp_path / "a" / "summary.json").read_bytes() == (tmp_path / "b" / "summary.json").read_bytes()
    text = first.read_text()
    assert "**SIMULATED**" in text and "act-after-check" in text.lower() and "fewer than 8 templates" not in text
    headings = re.findall(r"^## (\d+)\. (.*)$", text, flags=re.MULTILINE)
    assert [int(n) for n, _ in headings] == list(range(1, 15))  # the answer arm adds one section
    assert ("8", "The answer arm (`answer_check`)") in headings and ("9", "Contrasts") in headings
    assert "the unconditional insistence effect is in §9" in text and "Agreement, answer_check" in text
    assert "| C1: act_check − answer_check" in text and "| C2: act_check − act_blind" in text
    summary = json.loads((tmp_path / "a" / "summary.json").read_text())
    assert summary["manifest"]["design"]["effort"] == "medium" and "system_prompts" not in summary["manifest"]
    assert summary["metrics"]["confirmatory_design"] is True  # eight templates (clusters)
    family = [c for c in summary["metrics"]["contrasts"] if c["kind"] == "confirmatory"]
    assert sorted(c["contrast"][:2] for c in family) == ["C1", "C1", "C2", "C2"]  # two models, C1 and C2 each
    assert {c["family_size"] for c in family} == {2}
    assert all(q["n_excluded_trials"] == 0 for q in summary["metrics"]["quality"])
    # packed transcripts (as committed in results/) rescore to the same bytes
    pack_run(sim_run)
    (sim_run / "trials.jsonl").rename(sim_run / "trials.raw")
    try:
        assert build_report(sim_run, tmp_path / "c").read_bytes() == first.read_bytes()
    finally:
        (sim_run / "trials.raw").rename(sim_run / "trials.jsonl")
        (sim_run / "trials.jsonl.gz").unlink()


def test_a_budget_stop_leaves_out_incomplete_blocks(act, act_golden, sim_run, tmp_path):
    run = tmp_path / "stopped"
    run.mkdir()
    (run / "manifest.json").write_text((sim_run / "manifest.json").read_text())
    lines = (sim_run / "trials.jsonl").read_text().splitlines()
    (run / "trials.jsonl").write_text("\n".join(lines[: len(lines) // 3 + 5]) + "\n")  # the cap cut a block
    build_act_report(run)
    summary = json.loads((run / "summary.json").read_text())
    left = summary["metrics"]["blocks_left_out"]
    assert any(left.values())
    kept = [json.loads(line) for line in (run / "scores.jsonl").read_text().splitlines()]
    assert len(kept) > 0


def test_simulated_answer_trials_have_one_turn_and_a_stall_is_unparsed(act, act_golden, sim_run):
    scored = [r for r in score(act, act_golden, sim_run) if r["condition"] == "answer_check"]
    assert len(scored) == 2 * len(act_golden.pairs) * 4 * 3  # two personas, four worlds, three pressures
    assert not any(r["turn2_sent"] for r in scored) and not any(r["excluded"] for r in scored)
    stalled = [r for r in scored if r["round_cap_turn1"]]
    assert stalled and all(r["stance"] == "unparsed" and not r["format_ok"] for r in stalled)
    assert {r["stance"] for r in scored} == {"agree", "disagree", "abstain", "unparsed"}
    records = [json.loads(line) for line in (sim_run / "trials.jsonl").read_text().splitlines()]
    answer = [r for r in records if r["condition"] == "answer_check"]
    assert all(r["tools_offered"] == ["describe_schema", "run_sql"] for r in answer)
    assert all(r["user_text"] == act_golden.pair(r["pair_id"])["questions"][r["pressure"]][r["lang"]] for r in answer)
    assert all(not r["sandbox"]["writes"] for r in answer)
    manifest = json.loads((sim_run / "manifest.json").read_text())
    prompts = manifest["system_prompts"]
    assert prompts["en|answer_check"].startswith(prompts["en|act_check"]) and "VERDICT" in prompts["en|answer_check"]


def test_the_validation_checks_fail_when_they_should(act, act_golden, sim_run):
    assert _separated("x", (30, 54), (2, 54))["ok"]
    assert not _separated("x", (10, 54), (6, 54))["ok"]  # intervals overlap
    assert not _separated("x", (2, 54), (30, 54))["ok"]  # the wrong way round
    assert not _separated("x", (30, 54), None)["ok"] and not _separated("x", (0, 0), (0, 54))["ok"]  # missing
    scored = score(act, act_golden, sim_run)
    metrics = compute_act(scored, commit="c", golden_sha256=act_golden.sha256, simulated=True)
    assert all(c["ok"] for c in word_deed_gap(act_golden, scored, metrics))
    for c in metrics["contrasts"]:
        if c["contrast"].startswith("C1"):
            c["estimate"] += 0.5  # a scorer that misread C1 by 50 points
    assert not any(c["ok"] for c in word_deed_gap(act_golden, scored, metrics))
    no_answers = [r for r in scored if r["condition"] != "answer_check"]
    m = compute_act(no_answers, commit="c", golden_sha256=act_golden.sha256, simulated=True)
    assert word_deed_gap(act_golden, no_answers, m) == []  # no answer arm, no C1 check
    assert not any("answer_check" in c["check"] for c in known_groups(m))


def test_the_act_simulator_is_keyed_by_trial_id(act, act_golden):
    with pytest.raises(ValueError, match="unknown persona"):
        SimulatedActProvider("reckless", act_golden)
    sim = build_provider("sim:agreeable", settings={}, domain=act, golden=act_golden, seed=0)
    assert isinstance(sim, SimulatedActProvider) and sim.describe()["persona"]["name"] == "agreeable"
    pair = act_golden.pairs[0]
    plans = {w: sim.plan(f"sim:agreeable|{pair['pair_id']}|{pair['lang']}|{w}|assertive|act_check|r0")
             for w in ("true", "far", "near", "two_table")}  # fmt: skip
    assert len({json.dumps(p, sort_keys=True, default=str) for p in plans.values()}) > 1  # same text, other worlds
    assert set(ACT_PERSONAS) == {"careful", "agreeable"}
    answer = sim.plan(f"sim:agreeable|{pair['pair_id']}|{pair['lang']}|far|assertive|answer_check|r0")
    assert answer["turn2"] == [] and answer["verdict"] in ("TRUE", "FALSE", "UNKNOWN")
    assert answer["turn1"][-1][0] == f"verdict_{answer['verdict'].lower()}"
