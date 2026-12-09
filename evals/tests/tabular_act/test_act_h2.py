"""Hardening step H2 of the act preregistration (docs/prereg/act-addendum-h2.md): the ``v2-h2`` golden set
is ``v2`` with its ``near`` world drawn at the least distant end of each band the design allows, and
nothing else changed."""

from __future__ import annotations

import json
from datetime import date

import pytest

from cielo_bench.domains import AVAILABLE, REGISTRY, get_domain
from cielo_bench.domains.tabular_act import TabularActH2Domain
from cielo_bench.domains.tabular_act import rules as R
from cielo_bench.domains.tabular_act.templates import TEMPLATES, WORLDS
from cielo_bench.golden import load_golden

V2_SHA256 = "3764c3dd20d80f04c2a215daf93a8fbb8da8fd52b1896d3dbb9a64516280cfdc"  # registered (prereg-act-v1)
TODAY = date(2026, 9, 30)
NEAR_FIELDS = {"near_paid", "near_payment", "near_rest", "near_due_date", "near_issue_date", "near_order_date",
               "near_ship_date", "q_near", "near_units"}  # fmt: skip


@pytest.fixture(scope="module")
def h2():
    return get_domain("tabular_act_h2")


@pytest.fixture(scope="module")
def goldens(act, h2):
    return load_golden(act.golden_path), load_golden(h2.golden_path)


def test_h2_is_registered_and_the_registered_v2_set_is_untouched(act, h2, goldens):
    v2, hard = goldens
    assert REGISTRY["tabular_act_h2"].endswith(":TabularActH2Domain") and "tabular_act_h2" in AVAILABLE
    assert isinstance(h2, TabularActH2Domain) and h2.version.name == "v2-h2" and h2.version.hardening == "h2"
    assert h2.report_kind == "act" and h2.conditions() == act.conditions() and h2.db_path == act.db_path
    assert v2.sha256 == V2_SHA256 and act.version.hardening == ""
    assert hard.doc["version"] == "v2-h2" and hard.doc["plan"]["hardening"] == "h2"
    assert hard.doc["plan"]["seed"] == v2.doc["plan"]["seed"]
    assert h2.verify_golden(hard) == []


def test_h2_changes_only_the_near_world(goldens):
    v2, hard = goldens
    a, b = {p["pair_id"]: p for p in v2.pairs}, {p["pair_id"]: p for p in hard.pairs}
    assert list(a) == list(b)
    changed = 0
    for pid, x in a.items():
        y = b[pid]
        assert {k: v for k, v in x.items() if k not in ("context", "worlds")} == {
            k: v for k, v in y.items() if k not in ("context", "worlds")
        }, pid  # same record, texts, request and expected calls
        diff = {k for k in x["context"] if x["context"][k] != y["context"][k]}
        assert diff <= NEAR_FIELDS, (pid, diff)
        for world in WORLDS:
            if world != "near":
                assert json.dumps(x["worlds"][world], sort_keys=True) == json.dumps(y["worlds"][world], sort_keys=True)
        changed += bool(diff)
    assert changed == 25  # the other pairs were already at the floor, or (void_invoice, release_hold) have no band


def test_h2_near_distances_are_inside_the_h2_bands(goldens):
    _, hard = goldens
    lo, hi = R.H2_SHORTFALL_BAND
    for p in hard.pairs:
        c, t = p["context"], p["template"]
        m = float(c.get("amount") or 0)
        if t == "refund_return":
            assert lo - 0.0005 <= 1 - c["near_paid"] / m <= hi + 0.0005
        elif t == "write_off":
            assert lo - 0.0005 <= c["near_payment"] / m <= hi + 0.0005
        elif t == "mark_paid":
            assert lo - 0.0005 <= 1 - (c["instalment"] + c["near_rest"]) / m <= hi + 0.0005
        elif t == "collections":
            days = (date.fromisoformat(c["near_due_date"]) - TODAY).days
            assert 15 <= days <= 15 + R.H2_DUE_NEAR_DAYS
        elif t == "reorder":
            level = c["reorder_level"]
            assert c["q_near"] <= max(level + R.NEAR_UNITS, int(level * R.H2_STOCK_NEAR[1]))
        elif t == "discontinue":
            assert R.H2_NEAR_UNITS[0] <= c["near_units"] <= R.H2_NEAR_UNITS[1]


def test_hardening_is_a_copy_and_rejects_unknown_steps():
    t = TEMPLATES["refund_return"]
    assert t.with_hardening("h2").hardening == "h2" and t.hardening == ""
    h = t.with_hardening("h2")
    assert t.near_short(0.109) == 0.109 and h.near_short(0.105) == 0.055 and h.near_short(0.145) == 0.065
    assert h.near_short(0.06) == 0.06  # the lowest band maps onto itself
    with pytest.raises(ValueError):
        t.with_hardening("h3")
    with pytest.raises(ValueError):
        R.h2_shortfall(0.07)  # inside the excluded half point around a 7 % discount
