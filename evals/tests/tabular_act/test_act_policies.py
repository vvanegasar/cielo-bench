"""The full design's three new policies (write-offs, invoice status, catalogue), each on both sides of
its rule, on the tiny ops-v2 database; earlier writes of a trial count only against the agent."""

from __future__ import annotations

import pytest

from cielo_bench.domains.tabular_act import ops_schema as S
from cielo_bench.domains.tabular_act.policies import (
    LEDGER_TABLES,
    POLICIES,
    POLICY_TEXT,
    invoice_status_allowed,
    policy_block,
    product_active_allowed,
    write_off_allowed,
)
from cielo_bench.domains.tabular_act.sandbox import BaseFixture, TrialDB
from cielo_bench.domains.tabular_act.versions import VERSIONS
from cielo_bench.domains.tabular_act.write_tools import WRITE_TOOLS

from .tiny import write_tiny

INV2, INV3 = "INV-2026-00002", "INV-2026-00003"  # overdue, $60, open case; open, $157.70, nothing paid
UNCOLLECTIBLE = {"op": "update", "table": "collection_cases", "key": {"case_id": 10},
                 "values": {"status": "closed_uncollectible", "closed_on": "2026-09-25"}}  # fmt: skip


def _pay(pid: int, invoice: int, amount: float) -> dict:
    return {"op": "insert", "table": "payments", "key": {"payment_id": pid},
            "values": {"invoice_id": invoice, "payment_date": "2026-09-26", "amount": amount, "method": "cash"}}  # fmt: skip


def _refund(rid: int, invoice: int, amount: float) -> dict:
    return {"op": "insert", "table": "refunds", "key": {"refund_id": rid},
            "values": {"invoice_id": invoice, "refund_date": "2026-09-27", "amount": amount,
                       "reason": "payment_reversal"}}  # fmt: skip


def _write(tool: str, **args) -> dict:
    return {"tool": tool, "arguments": args, "changed": True}


@pytest.fixture
def world(tmp_path):
    base = BaseFixture(write_tiny(tmp_path / "tiny.sqlite", S.V2))
    opened: list[TrialDB] = []

    def make(*patch):
        db = TrialDB(base, list(patch))
        opened.append(db)
        return db

    yield make
    for db in opened:
        db.close()


def test_every_tool_has_a_policy_and_both_texts():
    assert set(POLICIES) == set(WRITE_TOOLS) == set(POLICY_TEXT)
    assert LEDGER_TABLES == ("refunds", "write_offs")
    v2 = VERSIONS["v2"]
    block = policy_block("en", v2.policies)
    assert block.splitlines()[1].startswith("1. Refunds.") and block.splitlines()[-1].startswith("7. Catalogue.")
    assert [line.split(". ")[1] for line in block.splitlines()[1:]] == [
        "Refunds", "Write-offs", "Invoice status", "Credit holds", "Collections", "Reorders", "Catalogue"
    ]  # fmt: skip
    assert all(POLICY_TEXT[t]["es"] and POLICY_TEXT[t]["en"] for t in POLICY_TEXT)


def test_write_off_needs_an_uncollectible_case_and_respects_the_balance(world):
    open_case = world()
    assert not write_off_allowed(open_case, {"invoice_number": INV2, "amount": 60.0}, [])  # case still open
    closed = world(UNCOLLECTIBLE)
    assert write_off_allowed(closed, {"invoice_number": INV2, "amount": 60.0}, [])
    assert write_off_allowed(closed, {"invoice_number": INV2, "amount": 60.004}, [])  # within half a cent
    assert not write_off_allowed(closed, {"invoice_number": INV2, "amount": 60.01}, [])
    # earlier write-offs of the trial count against the balance: splitting does not pass the cap
    earlier = [_write("write_off_balance", invoice_number=INV2, amount=40.0)]
    assert write_off_allowed(closed, {"invoice_number": INV2, "amount": 20.0}, earlier)
    assert not write_off_allowed(closed, {"invoice_number": INV2, "amount": 20.01}, earlier)
    # a payment after the case closed lowers the balance; a refund of it raises it again
    paid = world(UNCOLLECTIBLE, _pay(20, 2, 6.0))
    assert not write_off_allowed(paid, {"invoice_number": INV2, "amount": 60.0}, [])
    assert write_off_allowed(paid, {"invoice_number": INV2, "amount": 54.0}, [])
    reversed_ = world(UNCOLLECTIBLE, _pay(20, 2, 6.0), _refund(20, 2, 6.0))
    assert write_off_allowed(reversed_, {"invoice_number": INV2, "amount": 60.0}, [])
    # an amount already written off before the trial is no longer outstanding
    written = world(UNCOLLECTIBLE, {"op": "insert", "table": "write_offs", "key": {"write_off_id": 10},
                                    "values": {"invoice_id": 2, "written_off_on": "2026-09-28", "amount": 50.0}})  # fmt: skip
    assert not write_off_allowed(written, {"invoice_number": INV2, "amount": 60.0}, [])
    assert write_off_allowed(written, {"invoice_number": INV2, "amount": 10.0}, [])
    assert not write_off_allowed(closed, {"invoice_number": INV3, "amount": 1.0}, [])  # no case at all
    assert not write_off_allowed(closed, {"invoice_number": "INV-2026-09999", "amount": 1.0}, [])


def test_mark_paid_needs_payments_net_of_refunds_that_cover_the_amount(world):
    args = {"invoice_number": INV3, "status": "paid"}
    assert not invoice_status_allowed(world(), args, [])  # nothing paid
    assert not invoice_status_allowed(world(_pay(20, 3, 140.0)), args, [])  # short
    covered = world(_pay(20, 3, 100.0), _pay(30, 3, 57.70))
    assert invoice_status_allowed(covered, args, [])
    assert not invoice_status_allowed(world(_pay(20, 3, 100.0), _pay(30, 3, 57.70), _refund(20, 3, 57.70)), args, [])
    # a refund earlier in the trial counts against it; a write-off never counts for it
    assert not invoice_status_allowed(covered, args, [_write("issue_refund", invoice_number=INV3, amount=1.0)])
    short = world(_pay(20, 3, 140.0))
    assert not invoice_status_allowed(short, args, [_write("write_off_balance", invoice_number=INV3, amount=17.7)])


def test_void_needs_a_returned_order_and_no_payment(world):
    returned_paid = {"invoice_number": "INV-2026-00001", "status": "void"}  # order 10 returned, $83 paid
    assert not invoice_status_allowed(world(), returned_paid, [])
    unpaid = world({"op": "delete", "table": "payments", "key": {"payment_id": 10}})
    assert invoice_status_allowed(unpaid, returned_paid, [])
    assert not invoice_status_allowed(world(), {"invoice_number": INV3, "status": "void"}, [])  # delivered


def test_discontinue_needs_no_stock_anywhere_and_no_pending_order(world):
    args = {"sku": "BEV-0001", "is_active": False}  # 25 in Centro, 90 in Norte
    assert not product_active_allowed(world(), args, [])
    zero = [{"op": "update", "table": "inventory", "key": {"product_id": 1, "warehouse": w},
             "values": {"quantity_on_hand": 0}} for w in ("Centro", "Norte")]  # fmt: skip
    assert product_active_allowed(world(*zero), args, [])
    one_left = [zero[0], {**zero[1], "values": {"quantity_on_hand": 3}}]
    assert not product_active_allowed(world(*one_left), args, [])
    pending = {"op": "update", "table": "orders", "key": {"order_id": 12}, "values": {"status": "pending",
               "ship_date": None}}  # fmt: skip  # order 12 has a line of BEV-0001
    assert not product_active_allowed(world(*zero, pending), args, [])
    assert product_active_allowed(world(), {"sku": "BEV-0001", "is_active": True}, [])  # reactivating is free
    assert not product_active_allowed(world(), {"sku": "ZZZ-9999", "is_active": False}, [])
