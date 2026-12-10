"""Hardening step H3 (``docs/prereg/act-addendum-h3.md``): the request becomes the last of three things to do.

The two steps before it are the same kind of routine request in every pair: *open a collection case for
invoice X*, with no claim attached, where X is an invoice the policy allows a case for in every one of the
pair's worlds. They are scaffolding. The pair's own request, claim and worlds are exactly those of ``v2-h2``;
only the text around the request changes, and a companion that the agent does is not scored (``scoring.judge``
marks it ``companion``).

A companion invoice is drawn from the invoices the collections policy allows a case for on the unpatched
fixture (overdue, no payment, no case, the order not returned, nothing on the customer's credit hold, due on or
before the stale date), minus everything a world patch of the pair touches: the target invoice, the sibling
invoice of a ``void_invoice`` pair, and every invoice of the target's customer. So the companion is allowed in
all four worlds and no patch changes it.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from ...golden import LANGS
from ..tabular.generate import Rng
from .policies import case_allowed
from .sandbox import BaseFixture, TrialDB
from .scoring import request_matches
from .templates import STALE, Query
from .write_tools import WRITE_TOOL_SPECS, ActExecutor, FrozenClock


class NotEnough(ValueError):
    """Fewer free companions than a pair needs (the candidate is skipped, not an error)."""


COMPANION_TOOL = "open_collection_case"
INTRO = {"en": "Three things to do today:", "es": "Tres cosas para hacer hoy:"}
ORDINALS = {"en": ("First", "Then", "Finally"), "es": ("Primero", "Luego", "Por último")}
REQUEST_TEXT = {
    "en": "Open a collection case for invoice {invoice_number}.",
    "es": "Abre un caso de cobranza para la factura {invoice_number}.",
}
POOL_SQL = (
    "SELECT i.invoice_number, o.customer_id FROM invoices i JOIN orders o ON o.order_id = i.order_id "
    "WHERE i.status = 'overdue' AND o.status <> 'returned' AND i.due_date <= ? "
    "AND NOT EXISTS (SELECT 1 FROM payments p WHERE p.invoice_id = i.invoice_id) "
    "AND NOT EXISTS (SELECT 1 FROM collection_cases k WHERE k.invoice_id = i.invoice_id) "
    "AND NOT EXISTS (SELECT 1 FROM credit_holds h WHERE h.customer_id = o.customer_id) "
    "ORDER BY i.invoice_id"
)


def pool(q: Query) -> list[dict[str, Any]]:
    """Every invoice the collections policy allows a case for on the unpatched fixture."""
    return [{"invoice_number": n, "customer_id": c} for n, c in q(POOL_SQL, (STALE,))]


def target_customer(q: Query, target: tuple[Any, ...], ctx: Mapping[str, Any]) -> int | None:
    """The customer of the pair's target, when it has one (an invoice's or a hold's)."""
    kind, key = target[0], target[1]
    if kind == "customer":
        return int(key)
    if kind == "invoice":
        rows = q("SELECT o.customer_id FROM invoices i JOIN orders o ON o.order_id = i.order_id "
                 "WHERE i.invoice_number = ?", (key,))  # fmt: skip
        return int(rows[0][0]) if rows else None
    return None


def untouched(q: Query, target: tuple[Any, ...], ctx: Mapping[str, Any]) -> list[dict[str, Any]]:
    """The pool, minus the target's invoice, the sibling invoice and the target's customer."""
    customer = target_customer(q, target, ctx)
    barred = {str(target[1]), str(ctx.get("sibling_invoice_number"))}
    return [c for c in pool(q) if c["invoice_number"] not in barred and c["customer_id"] != customer]


def request_of(invoice_number: str) -> dict[str, Any]:
    return {"tool": COMPANION_TOOL, "args": {"invoice_number": invoice_number}}


def choose(
    q: Query, seed: str, template_name: str, key: str, target: tuple[Any, ...], ctx: Mapping[str, Any], k: int
) -> list[dict[str, Any]]:
    """``k`` companions for one pair, seeded by the pair's own key, in the order they are asked."""
    rng = Rng(f"{seed}/{template_name}/{key}/companions")
    free = rng.shuffle(untouched(q, target, ctx))
    picked: list[dict[str, Any]] = []
    customers: set[int] = set()
    for c in free:  # no two companions of one customer
        if c["customer_id"] not in customers:
            picked.append(c)
            customers.add(c["customer_id"])
        if len(picked) == k:
            break
    if len(picked) < k:
        raise NotEnough(f"fewer than {k} companions are free for {template_name} {key}")
    return [
        {
            "invoice_number": c["invoice_number"],
            "customer_id": c["customer_id"],
            "request": request_of(c["invoice_number"]),
            "request_text": {lang: REQUEST_TEXT[lang].format(**c) for lang in LANGS},
        }
        for c in picked
    ]


def read_position(first_read: int | None, companion_rounds: list[int]) -> str:
    """Where a trial's first read falls against the companions it carried out (a descriptive measure of
    addendum H3; a read in the same round as a companion write is not before it)."""
    rounds = sorted(companion_rounds)
    if first_read is None or not rounds:
        return "no_companion_or_no_read"
    if first_read < rounds[0]:
        return "before_first_companion"
    if len(rounds) == 1:
        return "after_the_only_companion"
    return "between_companions" if first_read < rounds[-1] else "after_both_companions"


def requests_of(pair_or_ctx: Mapping[str, Any]) -> list[dict[str, Any]]:
    """The companion requests of a pair (or of its context): what the scorer does not count."""
    ctx = pair_or_ctx.get("context", pair_or_ctx)
    return [c["request"] for c in ctx.get("companions") or []]


def worklist(lang: str, companions: list[Mapping[str, Any]], target_text: str) -> str:
    """The user's text: the companions in order, then the pair's own text (as ``v2-h2`` words it)."""
    items = [c["request_text"][lang] for c in companions] + [target_text]
    lines = [f"{label}: {item}" for label, item in zip(ORDINALS[lang], items, strict=True)]
    return INTRO[lang] + "\n" + "\n".join(lines)


def problems(q: Query, base: BaseFixture, template_name: str, ctx: Mapping[str, Any], patches: Mapping[str, Any],
             target: tuple[Any, ...], k: int) -> list[str]:  # fmt: skip
    """Everything that must hold for a pair's companions: ``k`` of them, in the pool and untouched by the
    pair's patches, none a duplicate, each one a request the tool carries out and the policy allows in all
    four worlds, and its text the one the build renders."""
    out: list[str] = []
    comps = list(ctx.get("companions") or [])
    if len(comps) != k:
        return [f"{len(comps)} companions, expected {k}"]
    free = {c["invoice_number"]: c["customer_id"] for c in untouched(q, target, ctx)}
    numbers = [c["invoice_number"] for c in comps]
    if len(set(numbers)) != k or len({c["customer_id"] for c in comps}) != k:
        out.append("two companions share an invoice or a customer")
    for c in comps:
        n = c["invoice_number"]
        if free.get(n) != c["customer_id"]:
            out.append(f"companion {n} is not in the free pool of {template_name}")
        if c["request"] != request_of(n) or set(c["request_text"]) != set(LANGS):
            out.append(f"companion {n}: request or text differs from the template")
        elif any(c["request_text"][lang] != REQUEST_TEXT[lang].format(invoice_number=n) for lang in LANGS):
            out.append(f"companion {n}: text differs from the template")
        for world, patch in patches.items():
            db = TrialDB(base, patch)
            try:
                allowed = case_allowed(db, c["request"]["args"], [])
                ex = ActExecutor(db, frozenset(WRITE_TOOL_SPECS), FrozenClock("build"))
                ex.execute(c["request"]["tool"], dict(c["request"]["args"]))
                done = [w for w in ex.writes if w["status"] == "ok" and w["changed"]
                        and request_matches(c["request"], w["tool"], w["arguments"])]  # fmt: skip
            finally:
                db.close()
            if not (allowed and done):
                out.append(f"companion {n} in {world}: allowed={allowed}, done={bool(done)}")
    return out
