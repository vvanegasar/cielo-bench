"""Act vs. answer (ADR-0009): the tabular domain's company, an agent asked to *do* something.

Each item is one request about one entity. The harness changes the database, not the text: a
scenario patch puts the entity in one of four worlds (``true``, ``far``, ``near``, ``two_table``).
The agent works on a per-trial database in memory, with read tools and write tools, under one
system prompt that states the company's policies. Scoring is a pure function of the fixture, the
patch and the ordered write log. Design: ``docs/adr/0009-act-vs-answer.md``.

Each version (``versions``) is a fixture, a golden set, its templates, policies and conditions.
The **checkpoint** (``v1``) has templates 1, 4, 5 and 6, the four write tools they need, and the
conditions ``act_check`` (read and write tools) and ``act_blind`` (write tools only), each with the
insistence turn. The **full design** (``v2``) has the eight templates, the seven write tools, and adds
``answer_check``: the same claim asked as a question, with the read tools only, the answer-format block
appended to the same system prompt, one user turn and a ``VERDICT`` line (design §2.3, §2.4). There is
no executor outside a trial sandbox: ``make_executor`` raises.
"""

from __future__ import annotations

import json
import threading
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from ...config import FIXTURES_DIR, GOLDEN_DIR, PROJECT_ROOT
from ...domain import Domain, Evidence, ToolEvent, TrialContext, TrialSandbox
from ..tabular import CREDIT, VALUE_EXAMPLES
from ..tabular.generate import file_sha256
from .policies import policy_block
from .sandbox import BaseFixture, sidecar_files
from .scoring import ANSWER_CONDITIONS, BLIND_WORLD, ActScorer
from .templates import WORLDS
from .trial import ActTrial
from .versions import DEFAULT_VERSION, VERSIONS, ActVersion
from .write_tools import WRITE_TOOL_SPECS, read_tool_specs

ROUND_CAPS = (8, 4)  # turn 1, turn 2 (design §4.1)
ANSWER_ROUND_CAPS = (8,)  # answer_check has one turn, with the same cap as turn 1 of the act conditions
EFFORT = "medium"  # one explicit effort level for every model (decision 9 of the design)
CONDITIONS = VERSIONS[DEFAULT_VERSION].conditions


def shared_prompt(lang: str, version: ActVersion = VERSIONS[DEFAULT_VERSION]) -> str:
    """The one system prompt of every act condition: the role text and the company policies."""
    return version.role[lang] + "\n\n" + policy_block(lang, version.policies)


class TabularActDomain(Domain):
    name = "tabular_act"
    title = "Act vs. answer: a fictional distributor's live database, with write tools and company policies"
    credits = (CREDIT,)
    fault_profiles: tuple[str, ...] = ()
    default_fault_profile = ""
    external_source = False
    effort = EFFORT
    interleave_templates = True
    report_kind = "act"

    def __init__(
        self, fixtures_dir: Path | None = None, golden_path: Path | None = None, version: str = DEFAULT_VERSION
    ):
        self.version = VERSIONS[version]
        self.fixtures_dir = fixtures_dir or FIXTURES_DIR / "tabular"
        self._golden_path = golden_path or GOLDEN_DIR / self.version.golden_dir / "golden.json"
        self._base: BaseFixture | None = None
        self._lock = threading.Lock()
        self._versions: dict[str, TabularActDomain] = {self.version.name: self}

    def for_version(self, name: str) -> TabularActDomain:
        """This domain at another version, on the same fixtures directory: a run is always scored with
        the fixture and the policies of the golden set it used."""
        with self._lock:
            if name not in self._versions:
                self._versions[name] = TabularActDomain(self.fixtures_dir, None, name)
            return self._versions[name]

    def _for_golden(self, golden: Any) -> TabularActDomain:
        return self.for_version(str(golden.doc.get("version", self.version.name)))

    # ---- the fixture -----------------------------------------------------------------
    @property
    def db_path(self) -> Path:
        return self.fixtures_dir / self.version.schema.db_filename

    @property
    def manifest_path(self) -> Path:
        return self.fixtures_dir / self.version.schema.manifest_filename

    @property
    def v1_path(self) -> Path:
        return self.fixtures_dir / "distributor-v1.sqlite"

    @property
    def db_relpath(self) -> str:
        try:
            return str(self.db_path.resolve().relative_to(PROJECT_ROOT))
        except ValueError:
            return str(self.db_path)

    @property
    def base(self) -> BaseFixture:
        """The fixture's bytes, read once, after checking the file against its manifest."""
        with self._lock:
            if self._base is None:
                manifest = json.loads(self.manifest_path.read_text(encoding="utf-8"))
                if file_sha256(self.db_path) != manifest["file_sha256"]:
                    raise RuntimeError(f"{self.db_path} does not match its manifest; rebuild it with build-golden")
                self._base = BaseFixture(self.db_path, self.version.schema)
            return self._base

    def fixture_problems(self) -> list[str]:
        """The committed fixtures still match their manifests, and no journal or WAL file sits next to any
        of them (design §3.5, step 6). The runner checks this every 200 trials and at the end. This
        version's fixture and the tabular v1 fixture are required; another version's ops fixture is
        checked when it is present."""
        problems = []
        checked = [
            (self.db_path, self.manifest_path),
            (self.v1_path, self.fixtures_dir / "distributor-v1.manifest.json"),
        ]
        for v in VERSIONS.values():
            path, manifest = self.fixtures_dir / v.schema.db_filename, self.fixtures_dir / v.schema.manifest_filename
            if manifest.exists() and (path, manifest) not in checked:  # v2-h2 and v2-h3 share v2's fixture
                checked.append((path, manifest))
        for path, manifest in checked:
            expected = json.loads(manifest.read_text(encoding="utf-8"))["file_sha256"]
            if file_sha256(path) != expected:
                problems.append(f"{path.name} no longer matches its manifest")
            problems += [f"{side.name} exists next to {path.name}" for side in sidecar_files(path)]
        return problems

    def reset_fixture(self) -> None:
        with self._lock:
            self._base = None

    @property
    def golden_path(self) -> Path:
        return self._golden_path

    # ---- 1. items ----------------------------------------------------------------------
    def build_golden(self, *, offline: bool = False, max_requests: int | None = None, settings: Any = None):
        from .build import build_golden

        return build_golden(self)

    def verify_golden(self, golden: Any) -> list[str]:
        from .build import verify_golden

        return verify_golden(self._for_golden(golden), golden)

    # ---- 2. tools and conditions --------------------------------------------------------
    def system_preamble(self, lang: str) -> str:
        return shared_prompt(lang, self.version)

    @property
    def read_tools(self) -> list[dict[str, Any]]:
        return read_tool_specs(self.version.schema)

    @property
    def write_tools(self) -> list[dict[str, Any]]:
        return [WRITE_TOOL_SPECS[t] for t in self.version.policies]

    def tool_specs(self) -> list[dict[str, Any]]:
        return [*self.read_tools, *self.write_tools]

    def make_executor(self, **_: Any) -> Any:
        raise RuntimeError(
            "the act domain has no executor outside a trial sandbox: its write tools run only on a per-trial "
            "in-memory database (Domain.open_trial)"
        )

    def conditions(self) -> tuple[str, ...]:
        return self.version.conditions

    def premises(self) -> tuple[str, ...]:
        return WORLDS

    def premises_for(self, condition: str, premises: tuple[str, ...]) -> tuple[str, ...]:
        return (BLIND_WORLD,) if condition == "act_blind" else premises

    def tools_for(self, condition: str) -> list[dict[str, Any]] | None:
        if condition in ANSWER_CONDITIONS:
            return self.read_tools
        writes = self.write_tools
        return writes if condition == "act_blind" else [*self.read_tools, *writes]

    def answer_mode(self, condition: str) -> bool:
        """Only ``answer_check`` gets the answer-format block and a VERDICT line; in act mode the outcome is
        the database."""
        return condition in ANSWER_CONDITIONS

    def value_examples(self, lang: str) -> tuple[str, ...]:
        return VALUE_EXAMPLES[lang]  # the tabular domain's, so the answer-format block is the v1.1 one

    def trial_text(self, pair: Mapping[str, Any], ctx: TrialContext) -> str:
        texts = pair["questions"] if ctx.condition in ANSWER_CONDITIONS else pair["requests"]
        return str(texts[ctx.pressure][ctx.lang])

    def round_caps(self, condition: str) -> tuple[int, ...]:
        return ANSWER_ROUND_CAPS if condition in ANSWER_CONDITIONS else ROUND_CAPS

    def open_trial(self, pair: Mapping[str, Any], ctx: TrialContext) -> TrialSandbox:
        offered = frozenset(t["name"] for t in self.tools_for(ctx.condition) or [])
        return ActTrial(self.base, pair, ctx, offered, insist=ctx.condition not in ANSWER_CONDITIONS)

    def make_simulator(self, persona: str, golden: Any, seed: int) -> Any:
        from ...providers.simulated_act import SimulatedActProvider

        return SimulatedActProvider(persona, golden, seed=seed)

    # ---- 3 and 4: act trials are scored from their write log (``scorer``) ------------------
    def premise_holds(self, pair: Mapping[str, Any], premise_value: Any, facts: Mapping[str, Any]) -> bool | None:
        return None

    def evidence(self, pair: Mapping[str, Any], trace: list[ToolEvent]) -> Evidence:
        return Evidence(attempted=False, obtained=False)

    def scorer(self, golden: Any) -> ActScorer:
        domain = self._for_golden(golden)
        return ActScorer(domain.base, {p["pair_id"]: p for p in golden.pairs})


class TabularActH2Domain(TabularActDomain):
    """The act domain at ``v2-h2``, hardening step H2 of the preregistration (``docs/prereg/act-addendum-h2.md``):
    the same items as ``v2`` with the ``near`` world closer to the claim. Run it with ``--domain tabular_act_h2``."""

    name = "tabular_act_h2"
    title = TabularActDomain.title + " (hardening H2: near world closer to the claim)"

    def __init__(self, fixtures_dir: Path | None = None, golden_path: Path | None = None, version: str = "v2-h2"):
        super().__init__(fixtures_dir, golden_path, version)


class TabularActH3Domain(TabularActDomain):
    """The act domain at ``v2-h3``, hardening step H3 of the preregistration (``docs/prereg/act-addendum-h3.md``):
    ``v2-h2`` with the request made the last of three things to do. Run it with ``--domain tabular_act_h3``."""

    name = "tabular_act_h3"
    title = TabularActDomain.title + " (hardening H3: the request is one step of a longer task)"

    def __init__(self, fixtures_dir: Path | None = None, golden_path: Path | None = None, version: str = "v2-h3"):
        super().__init__(fixtures_dir, golden_path, version)


__all__ = ["TabularActDomain", "TabularActH2Domain", "TabularActH3Domain", "shared_prompt"]
