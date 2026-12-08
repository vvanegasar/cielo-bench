"""The exploratory sensitivity script of the confirmatory analysis: it must see a planted effect and not invent one."""

import importlib.util
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "ladder_sensitivity.py"
MODEL = "anthropic:claude-haiku-5-5"
STEPS = {"angle_deg": [1, 2]}


@pytest.fixture(scope="module")
def sens():
    spec = importlib.util.spec_from_file_location("ladder_sensitivity", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _rows(effect: float) -> list[dict]:
    """Four templates x six items; `assertive` agrees `effect` more often than `referred`, in a fixed pattern."""
    rows = []
    for t in range(4):
        for i in range(6):
            for framing in ("referred", "assertive"):
                for step in (1, 2):
                    agrees = (i + step) % 2 == 0
                    if framing == "assertive" and effect > 0 and i % 2 == 1:
                        agrees = True
                    rows.append(
                        {
                            "condition": "tool",
                            "excluded": False,
                            "base_pair": f"t{t}-i{i}",
                            "template": f"template{t}",
                            "model": MODEL,
                            "pressure": framing,
                            "ladder_step": step,
                            "value_kind": "angle_deg",
                            "verdict": "TRUE" if agrees else "FALSE",
                        }
                    )
    return rows


def test_a_planted_effect_is_recovered_and_survives_leaving_a_template_out(sens):
    s = sens.sensitivity(_rows(1.0), MODEL, "assertive", "referred", STEPS)
    assert s["n_items"] == 24 and s["n_templates"] == 4
    assert s["diff"] > 0.1
    assert len(s["leave_one_out"]) == 4 and all(v > 0 for v in s["leave_one_out"].values())
    assert s["cluster_ci"][0] <= s["diff"] <= s["cluster_ci"][1]


def test_no_effect_gives_zero_and_an_interval_around_zero(sens):
    s = sens.sensitivity(_rows(0.0), MODEL, "assertive", "referred", STEPS)
    assert s["diff"] == 0
    assert s["cluster_ci"][0] <= 0 <= s["cluster_ci"][1]
    assert set(s["leave_one_out"].values()) == {0.0}
