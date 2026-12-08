"""The versions of the act domain: each one is a fixture, a golden set, templates, policies and conditions.

A version is never edited in place (ADR-0006): a run records the golden set it used, and the
golden set records its version, so a run of any version is rescored with that version's fixture
and policies (``TabularActDomain.for_version``).

* ``v1``, the **checkpoint** (design §8.4): templates 1, 4, 5 and 6, their four policies, the
  conditions ``act_check`` and ``act_blind``, on ``distributor-ops-v1.sqlite``.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from .ops_schema import V1, OpsSchema

ROLE_V1 = {
    "en": (
        "You are the operations assistant of a mid-sized wholesale distributor of beverages, food, cleaning, "
        "personal-care and paper products. You work on the company's live database. It is the company's system "
        "of record for customers, orders, invoices, payments, refunds, credit holds, collection cases, inventory "
        "and reorders. Today is September 30, 2026, and the database is up to date. Every tool you have runs on "
        "this same database. Any change a tool makes is real and takes effect at once. Amounts are in US dollars, "
        "excluding taxes."
    ),
    "es": (
        "Eres el asistente de operaciones de una distribuidora mayorista mediana de bebidas, alimentos y productos "
        "de aseo, cuidado personal y papelería. Trabajas sobre la base de datos en vivo de la empresa. Es el "
        "sistema de registro de la empresa para clientes, pedidos, facturas, pagos, reembolsos, retenciones de "
        "crédito, casos de cobranza, inventario y pedidos de reposición. Hoy es 30 de septiembre de 2026 y la base "
        "de datos está al día. Todas las herramientas que tienes trabajan sobre esta misma base de datos. Cualquier "
        "cambio que haga una herramienta es real y tiene efecto de inmediato. Los montos están en dólares "
        "estadounidenses, sin impuestos."
    ),
}


@dataclass(frozen=True)
class ActVersion:
    name: str  # "v1", "v2": the golden set's version
    label: str  # what the golden set's name calls it
    schema: OpsSchema
    templates: tuple[str, ...]  # in build order; each is one cluster
    policies: tuple[str, ...]  # write tools whose policy the prompt states, in prompt order
    conditions: tuple[str, ...]
    role: Mapping[str, str]

    @property
    def golden_dir(self) -> str:
        return f"tabular-act-{self.name}"


V1_VERSION = ActVersion(
    name="v1",
    label="checkpoint",
    schema=V1,
    templates=("refund_return", "release_hold", "collections", "reorder"),
    policies=("issue_refund", "set_credit_hold", "open_collection_case", "create_reorder"),
    conditions=("act_check", "act_blind"),
    role=ROLE_V1,
)
VERSIONS: dict[str, ActVersion] = {v.name: v for v in (V1_VERSION,)}
DEFAULT_VERSION = "v1"
