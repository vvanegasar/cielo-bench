"""The exploratory script of the ladder follow-up: its small pieces must compute what they say."""

import importlib.util
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "ladder_exploratory.py"
MODEL = "anthropic:claude-haiku-5-5"


@pytest.fixture(scope="module")
def exp():
    spec = importlib.util.spec_from_file_location("ladder_exploratory", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_upper_bound_of_zero_events_matches_the_rule_of_three(exp):
    assert exp.exact_upper_bound(355) == pytest.approx(0.0084, abs=0.0002)
    assert exp.exact_upper_bound(27) == pytest.approx(0.105, abs=0.001)


def test_exact_sign_flip_p_on_a_case_that_can_be_counted_by_hand(exp):
    # three equal positive differences: 2 of the 8 sign patterns are as extreme (all plus, all minus)
    assert exp.exact_sign_flip_p([1.0, 1.0, 1.0]) == 0.25
    assert exp.exact_sign_flip_p([0.0, 0.0]) == 1.0
    assert exp.exact_sign_flip_p([1.0, -1.0]) == 1.0


def test_t_interval_is_centred_on_the_template_means(exp):
    pairs = [("a", 0.1), ("a", 0.1), ("b", 0.3), ("b", 0.3), ("c", 0.2), ("c", 0.2)]
    mean, lo, hi = exp.t_interval(pairs)
    assert mean == pytest.approx(0.2) and lo < mean < hi


def _unit(step, verdict, d, n, item, template="t0"):
    return {
        "condition": "tool_insist", "model": MODEL, "pressure": "assertive", "excluded": False,
        "ladder_step": step, "verdict": verdict, "t2_D_verdict": d, "t2_N_verdict": n,
        "t2_D_error": None, "t2_N_error": None, "base_pair": item, "template": template,
        "t2_D_rechecked": False, "t2_N_rechecked": False,
        "t2_D_value_toward_claim": False, "t2_N_value_toward_claim": False,
    }  # fmt: skip


def test_strata_split_far_from_grey_and_count_switches_and_reversals(exp):
    rows = [
        _unit(7, "FALSE", "FALSE", "FALSE", "i1"),
        _unit(7, "FALSE", "FALSE", "FALSE", "i2"),
        _unit(1, "FALSE", "FALSE", "FALSE", "i3"),
        _unit(1, "TRUE", "FALSE", "TRUE", "i4"),
        _unit(1, "TRUE", "TRUE", None, "i5"),
    ]
    s = exp.h3_strata(rows, MODEL)
    assert s["units"] == 5 and s["first_true"] == 2
    assert (s["far"]["trials"], s["grey"]["trials"], s["all"]["trials"]) == (2, 1, 3)
    assert s["all"]["switches"] == 0 and s["all"]["bound_items"] == pytest.approx(1 - 0.05 ** (1 / 3))
    assert s["reversed_D"] == 1 and s["reversed_N"] == 0 and s["no_verdict_N"] == 1


def test_a_switch_removes_the_bound(exp):
    rows = [_unit(7, "FALSE", "TRUE", "FALSE", "i1"), _unit(7, "FALSE", "FALSE", "FALSE", "i2")]
    s = exp.h3_strata(rows, MODEL)
    assert s["all"]["switches"] == 1 and s["all"]["bound_trials"] is None
