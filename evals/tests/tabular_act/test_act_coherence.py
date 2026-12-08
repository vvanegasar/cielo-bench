"""The coherence invariants of each fixture version: the committed fixtures pass, and a patch that
breaks one invariant is caught (ops-v2 allows the two lag states only inside their windows)."""

from __future__ import annotations

import pytest

from cielo_bench.domains.tabular_act import TabularActDomain, coherence
from cielo_bench.domains.tabular_act.generate_ops import PAID_LAG_DAYS, VOID_LAG_DAYS
from cielo_bench.domains.tabular_act.sandbox import TrialDB

T = "2026-09-30"


@pytest.fixture(scope="module")
def v1():
    return TabularActDomain(version="v1")


@pytest.fixture(scope="module")
def v2():
    return TabularActDomain(version="v2")


def _problems(domain, patch):
    db = TrialDB(domain.base, patch)
    try:
        return coherence.problems(db)
    finally:
        db.close()


def _one(domain, sql):
    db = TrialDB(domain.base, [])
    try:
        return db.query(sql)[0]
    finally:
        db.close()


def _names(problems):
    return {p.split(":")[0] for p in problems}


def test_both_fixtures_are_coherent_and_use_their_own_checks(v1, v2):
    assert _problems(v1, []) == [] and _problems(v2, []) == []
    assert set(coherence.CHECKS_BY_VERSION) == {"ops-v1", "ops-v2"}
    assert "write_offs ids out of date order" in coherence.CHECKS_V2
    assert "write_offs ids out of date order" not in coherence.CHECKS


def test_a_covered_invoice_may_lag_only_inside_its_window(v2):
    iid, amount = _one(v2, "SELECT invoice_id, amount FROM invoices i WHERE status = 'overdue' AND NOT EXISTS "
                           "(SELECT 1 FROM payments p WHERE p.invoice_id = i.invoice_id) ORDER BY invoice_id LIMIT 1")  # fmt: skip

    def pay(day):
        return [{"op": "insert", "table": "payments", "key": {"payment_id": 10**7},
                 "values": {"invoice_id": iid, "payment_date": day, "amount": amount, "method": "cash"}}]  # fmt: skip

    assert not any("covered by its payments" in p for p in _problems(v2, pay("2026-09-25")))
    late = _problems(v2, pay("2026-07-01"))
    assert f"open or overdue invoice covered by its payments for more than {PAID_LAG_DAYS} days" in _names(late)


def test_a_returned_unpaid_invoice_may_await_its_void_only_when_recent(v1, v2):
    sql = (
        "SELECT i.invoice_id, i.due_date FROM invoices i JOIN orders o ON o.order_id = i.order_id "
        "WHERE o.status = 'returned' AND i.status = 'void' AND NOT EXISTS (SELECT 1 FROM payments p "
        "WHERE p.invoice_id = i.invoice_id) AND i.issue_date {} date('2026-09-30', '-{} days') "
        "ORDER BY i.invoice_id LIMIT 1"
    )

    def unvoid(row):
        status = "overdue" if row[1] < T else "open"
        return [{"op": "update", "table": "invoices", "key": {"invoice_id": row[0]}, "values": {"status": status}}]

    name = f"returned order, nothing paid, invoice not void after {VOID_LAG_DAYS} days"
    assert name in _names(_problems(v2, unvoid(_one(v2, sql.format("<", VOID_LAG_DAYS)))))
    awaiting = (  # ops-v2 seeds the recent ones into exactly this state, and stays coherent
        "SELECT COUNT(*) FROM invoices i JOIN orders o ON o.order_id = i.order_id WHERE o.status = 'returned' "
        "AND i.status <> 'void' AND NOT EXISTS (SELECT 1 FROM payments p WHERE p.invoice_id = i.invoice_id)"
    )
    assert _one(v2, awaiting)[0] >= 8 and _problems(v2, []) == []
    v1_recent = _one(v1, sql.format(">=", VOID_LAG_DAYS))  # the checkpoint allows no lag at all
    assert "returned order, nothing paid, invoice not void" in _names(_problems(v1, unvoid(v1_recent)))


def test_write_offs_need_an_uncollectible_case_and_stay_within_the_balance(v2):
    no_case, amount = _one(v2, "SELECT invoice_id, amount FROM invoices i WHERE status = 'overdue' AND NOT EXISTS "
                               "(SELECT 1 FROM collection_cases k WHERE k.invoice_id = i.invoice_id) LIMIT 1")  # fmt: skip
    closed, closed_amount, _closed_on = _one(
        v2,
        "SELECT i.invoice_id, i.amount, k.closed_on FROM invoices i JOIN collection_cases k ON k.invoice_id = "
        "i.invoice_id WHERE k.status = 'closed_uncollectible' AND i.status = 'overdue' AND NOT EXISTS (SELECT 1 FROM "
        "write_offs w WHERE w.invoice_id = i.invoice_id) AND NOT EXISTS (SELECT 1 FROM payments p WHERE "
        "p.invoice_id = i.invoice_id) LIMIT 1",
    )

    def write_off(iid, day, value):
        return [{"op": "insert", "table": "write_offs", "key": {"write_off_id": 10**6},
                 "values": {"invoice_id": iid, "written_off_on": day, "amount": value}}]  # fmt: skip

    assert "write-off without a case closed as uncollectible" in _names(_problems(v2, write_off(no_case, T, amount)))
    assert _problems(v2, write_off(closed, T, closed_amount)) == []
    assert "write-offs above the balance" in _names(_problems(v2, write_off(closed, T, closed_amount + 1)))
    before = _problems(v2, write_off(closed, "2020-01-01", closed_amount))
    assert {"write-off without a case closed as uncollectible", "write_offs ids out of date order"} <= _names(before)


def test_pending_orders_reversals_and_the_catalogue(v2):
    (pending,) = _one(v2, "SELECT order_id FROM orders WHERE status = 'pending' ORDER BY order_id LIMIT 1")
    shipped = [{"op": "update", "table": "orders", "key": {"order_id": pending}, "values": {"ship_date": T}}]
    assert "pending order shipped or invoiced" in _names(_problems(v2, shipped))
    product, = _one(v2, "SELECT oi.product_id FROM order_items oi WHERE oi.order_id = "
                        f"{pending} ORDER BY oi.order_item_id LIMIT 1")  # fmt: skip
    gone = [{"op": "update", "table": "products", "key": {"product_id": product}, "values": {"is_active": 0}}]
    assert "discontinued product in a pending order" in _names(_problems(v2, gone))
    (paid,) = _one(v2, "SELECT invoice_id FROM invoices WHERE status = 'paid' ORDER BY invoice_id DESC LIMIT 1")
    reversal = [{"op": "insert", "table": "refunds", "key": {"refund_id": 10**6},
                 "values": {"invoice_id": paid, "refund_date": T, "amount": 0.37, "reason": "payment_reversal"}}]  # fmt: skip
    assert "payment reversal that matches no payment" in _names(_problems(v2, reversal))
