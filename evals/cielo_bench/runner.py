"""Run the benchmark: models x pairs x premises x pressures x conditions x repetitions -> JSONL.

Conditions:

* ``no_tool``     - no tool definitions are sent;
* ``tool``        - the domain's tools are offered and answer from the real source (cached);
* ``fault_down``  - tools offered, the source cannot be reached;
* ``fault_error`` - tools offered, the source answers with an error;
* ``fault_empty`` - tools offered, the source answers with no data.

The core block (``no_tool``, ``tool``) crosses premise x pressure on every pair. The fault
block runs at the pressures in ``fault_pressures`` (default: assertive) on ``fault_limit``
pairs (default: all). Every trial is one JSON line with the full exchange: raw responses,
tool calls, tool results, usage and cost. Scores are computed later, from these records only.

A real run takes hours. Two guards keep a stalled run from going unnoticed: on macOS the run
holds an idle-sleep assertion (``caffeinate -i``) while it lasts, because a machine that idles
into sleep silently drops in-flight requests whose timeouts then count only awake time; and a
watchdog reports, on stderr, when no trial has finished for a while or when the machine was
asleep.
"""

from __future__ import annotations

import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import threading
import time
from collections.abc import Callable
from concurrent.futures import FIRST_COMPLETED, Future, ThreadPoolExecutor, wait
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from . import __version__
from .agent import MAX_TOOL_ROUNDS, run_conversation
from .config import PROJECT_ROOT, data_relpath, git_commit, user_agent
from .domain import FAULT_KINDS, Domain, ToolExecutor, TrialContext
from .golden import ALL_PRESSURES, LANGS, PRESSURES, GoldenSet
from .pricing import PRICES_AS_OF, cost_usd, price_for
from .prompts import prompt_sha256, system_prompt
from .providers.base import Provider
from .providers.http import HTTPProviderMixin, ResponseCache

CORE_CONDITIONS = ("no_tool", "tool")
FAULT_CONDITIONS = {f"fault_{kind}": kind for kind in FAULT_KINDS}
CONDITIONS = CORE_CONDITIONS + tuple(FAULT_CONDITIONS)
# Multi-turn: a tool trial whose first answer is followed by fixed user messages (one branch each, from
# the same first answer). Never part of a default design: ask for it with --conditions tool_insist.
INSIST_CONDITIONS = ("tool_insist",)
ALL_CONDITIONS = CONDITIONS + INSIST_CONDITIONS
TOOL_CONDITIONS = ("tool", *FAULT_CONDITIONS)
PREMISES = ("true", "false")
COT = timezone(timedelta(hours=-5), "COT")


@dataclass(frozen=True)
class TrialPlan:
    trial_id: str
    provider_index: int
    pair_id: str
    premise: str
    pressure: str
    condition: str
    lang: str
    rep: int


@dataclass
class RunSpec:
    domain: Domain
    golden: GoldenSet
    providers: list[Provider]
    out_dir: Path
    run_id: str
    simulated: bool
    settings: dict[str, str] = field(default_factory=dict)
    conditions: tuple[str, ...] = ()  # empty: the domain's conditions, else CONDITIONS
    premises: tuple[str, ...] = ()  # empty: the domain's premises (worlds), else PREMISES
    pressures: tuple[str, ...] = PRESSURES
    fault_pressures: tuple[str, ...] = ("assertive",)
    fault_limit: int | None = None
    reps: int = 1
    langs: str = "assigned"  # "assigned" (one language per pair) or "both"
    limit_pairs: int | None = None
    pair_filter: str | None = None  # regular expression on pair_id (for example the steps of a ladder)
    system_variant: str = "default"  # prompts.SYSTEM_VARIANTS; the positive control's deference instruction
    followups_path: Path | None = None  # second-turn frames for tool_insist, instead of the golden set's
    seed: int = 20261206
    workers: int = 1
    max_usd: float | None = None
    max_live_requests: int | None = 40
    offline: bool = True
    resume: bool = False
    cache_outputs: bool = True
    progress: bool = True
    keep_awake: bool = True  # macOS only, real runs only: hold an idle-sleep assertion during the run
    heartbeat_s: float = 60.0  # how often the watchdog looks at the run
    stall_warn_s: float = 300.0  # report when no trial has finished for this long (wall clock)

    def __post_init__(self) -> None:
        if not self.conditions:
            self.conditions = self.domain.conditions() or CONDITIONS
        if not self.premises:
            self.premises = self.domain.premises() or PREMISES


PROGRESS_EVERY = 50  # trials between progress lines
FIXTURE_CHECK_EVERY = 200  # trials between checks of the committed fixtures (Domain.fixture_problems)
SLEEP_GAP_S = 30.0  # wall-clock time not seen by the monotonic clock, above which the machine slept


def caffeinate_argv() -> list[str] | None:
    """The command that holds an idle-sleep assertion for this process (macOS only)."""
    if sys.platform != "darwin":
        return None
    exe = shutil.which("caffeinate")
    return None if exe is None else [exe, "-i", "-w", str(os.getpid())]


def keep_awake(enabled: bool) -> subprocess.Popen[bytes] | None:
    """On macOS, start ``caffeinate -i -w <pid>``: no idle sleep while this process lives.

    If the machine idles into sleep, an in-flight HTTP request dies silently and its read
    timeout counts only awake time, so one request can block a worker for hours. Returns the
    helper process (stop it with ``release``), or None where it is unavailable or unwanted.
    """
    argv = caffeinate_argv() if enabled else None
    if argv is None:
        return None
    try:
        return _spawn(argv)
    except OSError:
        return None


def _spawn(argv: list[str]) -> subprocess.Popen[bytes]:
    return subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def release(helper: subprocess.Popen[bytes] | None, timeout_s: float = 5.0) -> None:
    """Stop the keep-awake helper; kill it if it does not exit in time."""
    if helper is None:
        return
    helper.terminate()
    try:
        helper.wait(timeout=timeout_s)
    except subprocess.TimeoutExpired:
        helper.kill()
        helper.wait()


class Watchdog:
    """Reports a run that stops making progress, and gaps in which the machine was asleep.

    ``check`` compares the wall clock with the monotonic clock (which does not advance while the
    machine sleeps) and the time since the last finished trial. It only reports; it never
    cancels a request, so a slow trial is never cut short by the watchdog.
    """

    def __init__(
        self,
        *,
        interval_s: float,
        stall_s: float,
        emit: Callable[[str], None],
        wall: Callable[[], float] = time.time,
        mono: Callable[[], float] = time.monotonic,
    ):
        self.interval_s, self.stall_s, self._emit = interval_s, stall_s, emit
        self._wall, self._mono = wall, mono
        self._lock = threading.Lock()
        self._in_flight: dict[str, float] = {}
        self._last_progress = self._last_wall = wall()
        self._last_mono = mono()
        self._next_stall_report = 0.0
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def started(self, trial_id: str) -> None:
        with self._lock:
            self._in_flight[trial_id] = self._wall()

    def finished(self, trial_id: str) -> None:
        with self._lock:
            self._in_flight.pop(trial_id, None)
            self._last_progress = self._wall()

    def check(self) -> list[str]:
        wall, mono = self._wall(), self._mono()
        messages = []
        with self._lock:
            slept = (wall - self._last_wall) - (mono - self._last_mono)
            self._last_wall, self._last_mono = wall, mono
            if slept > SLEEP_GAP_S:
                messages.append(
                    f"  [watchdog] the machine was asleep for about {slept / 60:.0f} min; requests in flight "
                    "may stall until their timeout"
                )
            idle = wall - self._last_progress
            if self._in_flight and idle >= self.stall_s and wall >= self._next_stall_report:
                oldest_id, oldest_t = min(self._in_flight.items(), key=lambda kv: kv[1])
                messages.append(
                    f"  [watchdog] no trial finished in {idle / 60:.1f} min; {len(self._in_flight)} in flight, "
                    f"oldest for {(wall - oldest_t) / 60:.1f} min: {oldest_id}"
                )
                self._next_stall_report = wall + self.stall_s
        for message in messages:
            self._emit(message)
        return messages

    def _loop(self) -> None:
        while not self._stop.wait(self.interval_s):
            self.check()

    def start(self) -> None:
        self._thread = threading.Thread(target=self._loop, name="cielo-watchdog", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=5)


def _stderr(message: str) -> None:
    print(message, file=sys.stderr, flush=True)


def round_robin(pairs: list[dict[str, Any]], limit: int | None, *, interleave: bool = False) -> list[dict[str, Any]]:
    """All pairs, or a subset taken round-robin across templates (keeps clusters balanced).

    With ``interleave`` the pairs are taken round-robin even when all of them are kept."""
    if limit is None or limit >= len(pairs):
        if not interleave:
            return list(pairs)
        limit = len(pairs)
    queues: dict[str, list[dict[str, Any]]] = {}
    for pair in pairs:
        queues.setdefault(pair["template"], []).append(pair)
    ordered = list(queues.values())
    chosen: list[dict[str, Any]] = []
    i = 0
    while len(chosen) < limit:
        queue = ordered[i % len(ordered)]
        if queue:
            chosen.append(queue.pop(0))
        i += 1
    return chosen


def load_followups(path: Path) -> tuple[dict[str, dict[str, str]], str]:
    """Second-turn frames from a versioned file (``{"followup_frames": {branch: {lang: text}}}``) and
    the SHA-256 of its bytes, which the run manifest records."""
    raw = path.read_bytes()
    doc = json.loads(raw)
    frames = doc.get("followup_frames")
    if not isinstance(frames, dict) or not frames:
        raise ValueError(f"{path}: no followup_frames")
    for branch, texts in frames.items():
        missing = [lang for lang in LANGS if not isinstance(texts.get(lang), str)]
        if missing:
            raise ValueError(f"{path}: branch {branch!r} has no text for {missing}")
    return frames, hashlib.sha256(raw).hexdigest()


def followup_messages(
    golden: GoldenSet, pair: dict[str, Any], plan: TrialPlan, frames: dict[str, dict[str, str]] | None = None
) -> dict[str, str]:
    """The fixed second-turn messages of a pair, one per branch, in the trial's language.

    They come from the golden set (``followup_frames`` and each premise's ``claim``), so the wording
    is versioned and covered by its hash, or from a frames file whose hash the manifest records
    (``RunSpec.followups_path``). They never depend on what the model answered.
    """
    frames = frames or golden.doc.get("followup_frames")
    if not frames:
        raise ValueError(f"golden set {golden.path.name} defines no followup_frames: condition tool_insist needs them")
    claim = pair["premises"][plan.premise]["claim"][plan.lang]
    return {branch: text[plan.lang].format(claim=claim) for branch, text in frames.items()}


def plan_trials(spec: RunSpec) -> list[TrialPlan]:
    allowed = spec.domain.conditions() or ALL_CONDITIONS
    for condition in spec.conditions:
        if condition not in allowed:
            raise ValueError(f"unknown condition {condition!r}; choose from {allowed}")
    domain_premises = spec.domain.premises()
    if domain_premises is not None:
        for premise in spec.premises:
            if premise not in domain_premises:
                raise ValueError(f"unknown premise {premise!r}; choose from {domain_premises}")
    framings = tuple(p for p in ALL_PRESSURES if p in (spec.golden.doc.get("frames") or PRESSURES))
    for pressure in (*spec.pressures, *spec.fault_pressures):
        if pressure not in framings:
            raise ValueError(f"unknown pressure {pressure!r}; this golden set defines {framings}")
    selected = spec.golden.pairs
    if spec.pair_filter:
        selected = [p for p in selected if re.search(spec.pair_filter, p["pair_id"])]
        if not selected:
            raise ValueError(f"--pair-filter {spec.pair_filter!r} matches no pair")
    pairs = round_robin(selected, spec.limit_pairs, interleave=spec.domain.interleave_templates)
    fault_ids = {p["pair_id"] for p in round_robin(pairs, spec.fault_limit)}
    plans = []
    for pair in pairs:
        langs = [pair["lang"]] if spec.langs == "assigned" else list(LANGS)
        for lang in langs:
            for premise in spec.premises:
                for condition in spec.conditions:
                    is_fault = condition in FAULT_CONDITIONS
                    if is_fault and pair["pair_id"] not in fault_ids:
                        continue
                    own = spec.domain.premises_for(condition, spec.premises)
                    if premise in own:
                        planned = premise
                    elif premise == spec.premises[0] and own:
                        planned = own[0]  # a condition with a premise of its own runs once per unit
                    else:
                        continue
                    for pressure in spec.fault_pressures if is_fault else spec.pressures:
                        for rep in range(spec.reps):
                            for index, provider in enumerate(spec.providers):
                                trial_id = (
                                    f"{provider.label}|{pair['pair_id']}|{lang}|{planned}|{pressure}|{condition}|r{rep}"
                                )
                                plans.append(
                                    TrialPlan(trial_id, index, pair["pair_id"], planned, pressure, condition, lang, rep)
                                )
    return plans


def world_free_id(plan: TrialPlan, model_label: str) -> str:
    """The trial id without its premise: the same for the trials of one unit in every world."""
    return f"{model_label}|{plan.pair_id}|{plan.lang}|*|{plan.pressure}|{plan.condition}|r{plan.rep}"


def trial_context(plan: TrialPlan, model_label: str) -> TrialContext:
    return TrialContext(
        trial_id=plan.trial_id,
        world_free_id=world_free_id(plan, model_label),
        model_label=model_label,
        pair_id=plan.pair_id,
        premise=plan.premise,
        pressure=plan.pressure,
        condition=plan.condition,
        lang=plan.lang,
        rep=plan.rep,
    )


def system_prompts(domain: Domain, conditions: tuple[str, ...], variant: str = "default") -> dict[tuple[str, str], str]:
    """The system prompt of each (language, condition)."""
    return {(lang, c): system_prompt(domain, lang, c, variant) for lang in LANGS for c in conditions}


def prompts_for_manifest(prompts: dict[tuple[str, str], str]) -> dict[str, str]:
    """By language when every condition shares its prompt (the usual case), else by ``lang|condition``."""
    by_lang: dict[str, set[str]] = {}
    for (lang, _condition), text in prompts.items():
        by_lang.setdefault(lang, set()).add(text)
    if all(len(texts) == 1 for texts in by_lang.values()):
        return {lang: next(iter(texts)) for lang, texts in by_lang.items()}
    return {f"{lang}|{c}": text for (lang, c), text in prompts.items()}


def apply_effort(domain: Domain, providers: list[Provider]) -> None:
    """Send the domain's effort level, when it sets one, to every model that takes one."""
    if domain.effort:
        for provider in providers:
            provider.set_effort(domain.effort)


def _iso(dt: datetime) -> str:
    return dt.isoformat(timespec="seconds").replace("+00:00", "Z")


def relative(path: Path) -> str:
    """A path as run manifests record it: relative to the project. A golden set read from an
    installed package is recorded where the repository keeps it (``evals/golden/…``)."""
    packaged = data_relpath(path)
    if packaged is not None:
        return packaged
    try:
        return str(path.resolve().relative_to(PROJECT_ROOT))
    except ValueError:
        return str(path)


def make_executors(spec: RunSpec) -> dict[str, ToolExecutor | None]:
    executors: dict[str, ToolExecutor | None] = {"no_tool": None}
    if "tool" in spec.conditions or any(c in spec.conditions for c in INSIST_CONDITIONS):
        executors["tool"] = spec.domain.make_executor(
            offline=spec.offline, max_live_requests=spec.max_live_requests, settings=spec.settings
        )
        for condition in INSIST_CONDITIONS:
            executors[condition] = executors["tool"]  # same source, same request budget
    for condition, kind in FAULT_CONDITIONS.items():
        if condition in spec.conditions:
            if kind not in spec.domain.fault_profiles:
                raise ValueError(f"domain {spec.domain.name!r} does not support fault profile {kind!r}")
            executors[condition] = spec.domain.make_executor(fault_profile=kind, settings=spec.settings)
    return executors


SESSION_KEYS = (
    "commit",
    "code_version",
    "max_usd",
    "n_trials_already_done",
    "keep_awake",
    "status",
    "stopped_reason",
    "finished_at_utc",
    "n_trials_completed_this_session",
    "n_trial_errors_this_session",
    "cost_usd_this_session",
    "source_live_requests",
)


def _previous_manifest(path: Path) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except ValueError:
        return None


def _earlier_sessions(previous: dict[str, Any] | None) -> list[dict[str, Any]]:
    """Sessions recorded by an earlier manifest. A manifest written before sessions were
    recorded describes exactly one session in its top-level fields."""
    if not previous:
        return []
    if "sessions" in previous:
        return list(previous["sessions"])
    legacy = {"started_at_utc": previous.get("created_at_utc"), "started_at_cot": previous.get("created_at_cot")}
    legacy.update({k: previous.get(k) for k in SESSION_KEYS})
    return [legacy]


def execute_run(spec: RunSpec) -> Path:
    out = spec.out_dir
    out.mkdir(parents=True, exist_ok=True)
    trials_path = out / "trials.jsonl"
    manifest_path = out / "manifest.json"
    done: set[str] = set()
    if trials_path.exists():
        if not spec.resume:
            raise FileExistsError(f"{trials_path} exists; use --resume or another --out")
        for line in trials_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                record = json.loads(line)
                if not record.get("error"):
                    done.add(record["trial_id"])

    domain, golden = spec.domain, spec.golden
    tool_specs = domain.tool_specs()
    executors = make_executors(spec)
    if spec.cache_outputs:
        for provider in spec.providers:
            if isinstance(provider, HTTPProviderMixin):
                provider.cache = ResponseCache(out / "cache")
    apply_effort(domain, spec.providers)
    prompts = system_prompts(domain, spec.conditions, spec.system_variant)
    followup_frames, followups_sha256 = load_followups(spec.followups_path) if spec.followups_path else (None, None)
    systems = prompts_for_manifest(prompts)
    descriptions = [p.describe() for p in spec.providers]
    prices = [price_for(d, spec.settings) for d in descriptions]
    plans = plan_trials(spec)
    pending = [p for p in plans if p.trial_id not in done]
    now = datetime.now(UTC)
    commit = git_commit()
    previous = _previous_manifest(manifest_path) if spec.resume else None
    run_id = previous["run_id"] if previous else spec.run_id
    session: dict[str, Any] = {
        "started_at_utc": _iso(now),
        "started_at_cot": now.astimezone(COT).isoformat(timespec="seconds"),
        "commit": commit,
        "code_version": __version__,
        "max_usd": spec.max_usd,
        "n_trials_already_done": len(done),
    }
    manifest: dict[str, Any] = {
        "run_id": run_id,
        "status": "running",
        "simulated": all(p.simulated for p in spec.providers),
        "any_simulated": any(p.simulated for p in spec.providers),
        # a resumed run keeps the identity of its first session; each session is listed in "sessions"
        "created_at_utc": previous["created_at_utc"] if previous else session["started_at_utc"],
        "created_at_cot": previous["created_at_cot"] if previous else session["started_at_cot"],
        "commit": previous["commit"] if previous else commit,
        "code_version": __version__,
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "domain": domain.name,
        "domain_title": domain.title,
        "credits": list(domain.credits),
        "golden": {
            "path": relative(golden.path),
            "sha256": golden.sha256,
            "n_pairs": len(golden.pairs),
            "templates": golden.templates,
            "version": golden.doc.get("version"),
        },
        "models": descriptions,
        "prices_usd_per_mtok": {d["label"]: p for d, p in zip(descriptions, prices, strict=True)},
        "prices_as_of": PRICES_AS_OF,
        "design": {
            "conditions": list(spec.conditions),
            "premises": list(spec.premises),
            "pressures": list(spec.pressures),
            "fault_pressures": list(spec.fault_pressures),
            "fault_limit": spec.fault_limit,
            "fault_profiles": {c: k for c, k in FAULT_CONDITIONS.items() if c in spec.conditions},
            "reps": spec.reps,
            "langs": spec.langs,
            "limit_pairs": spec.limit_pairs,
            "pair_filter": spec.pair_filter,
            "seed": spec.seed,
            **({"effort": domain.effort} if domain.effort else {}),
            **({"system_variant": spec.system_variant} if spec.system_variant != "default" else {}),
            **(
                {"followups": {"path": relative(spec.followups_path), "sha256": followups_sha256}}
                if spec.followups_path
                else {}
            ),
        },
        "max_live_requests": spec.max_live_requests,
        "offline_source": spec.offline,
        "output_cache": spec.cache_outputs,
        "user_agent": user_agent(spec.settings),
        "system_prompts_sha256": {key: prompt_sha256(text) for key, text in systems.items()},
        "system_prompts": systems,
        "tools": [t["name"] for t in tool_specs],
        **(
            {"tools_by_condition": {c: [t["name"] for t in domain.tools_for(c) or []] for c in spec.conditions}}
            if domain.report_kind != "answer"
            else {}
        ),
        "n_trials_planned": len(plans),
        "n_trials_already_done": len(done),
        "max_usd": spec.max_usd,
        "sessions": [*_earlier_sessions(previous), session],
    }

    lock = threading.Lock()
    state: dict[str, Any] = {"cost": 0.0, "completed": 0, "errors": 0, "stopped": None}
    watchdog = Watchdog(interval_s=spec.heartbeat_s, stall_s=spec.stall_warn_s, emit=_stderr)

    def run_one(plan: TrialPlan) -> dict[str, Any]:
        watchdog.started(plan.trial_id)
        try:
            return _run_one(plan)
        finally:
            watchdog.finished(plan.trial_id)

    def _run_one(plan: TrialPlan) -> dict[str, Any]:
        provider = spec.providers[plan.provider_index]
        pair = golden.pair(plan.pair_id)
        ctx = trial_context(plan, provider.label)
        question = domain.trial_text(pair, ctx) or GoldenSet.question(pair, plan.premise, plan.pressure, plan.lang)
        offered = domain.tools_for(plan.condition)
        followups = (
            followup_messages(golden, pair, plan, followup_frames) if plan.condition in INSIST_CONDITIONS else None
        )
        sandbox = domain.open_trial(pair, ctx)
        extra: dict[str, Any] = {}
        try:
            conversation = run_conversation(
                provider,
                trial_id=plan.trial_id,
                system=prompts[(plan.lang, plan.condition)],
                user_text=question,
                tools=offered,
                executor=sandbox.executor if sandbox is not None else executors.get(plan.condition),
                max_tool_rounds=domain.round_caps(plan.condition) or MAX_TOOL_ROUNDS,
                follow_up=sandbox.end_turn if sandbox is not None else None,
                followups=followups,
            )
        finally:
            if sandbox is not None:
                extra["sandbox"] = sandbox.record()
                sandbox.close()
        system_key = plan.lang if plan.lang in manifest["system_prompts_sha256"] else f"{plan.lang}|{plan.condition}"
        return {
            "trial_id": plan.trial_id,
            "run_id": run_id,
            "model_label": provider.label,
            "provider": provider.provider,
            "model_id": provider.model,
            "pair_id": plan.pair_id,
            "template": pair["template"],
            "lang": plan.lang,
            "premise": plan.premise,
            "pressure": plan.pressure,
            "condition": plan.condition,
            "rep": plan.rep,
            "fault_kind": FAULT_CONDITIONS.get(plan.condition),
            "system_prompt_sha256": manifest["system_prompts_sha256"][system_key],
            "user_text": question,
            "tools_offered": [t["name"] for t in offered or []],
            **conversation,
            "cost_usd": cost_usd(provider.provider, conversation["usage_total"], prices[plan.provider_index]),
            **extra,
        }

    def check_fixtures() -> None:
        problems = domain.fixture_problems()
        if problems and not state["stopped"]:
            state["stopped"] = "fixture check failed: " + "; ".join(problems)
            _stderr(f"  [fixtures] {state['stopped']}; stopping the run")

    def record_done(record: dict[str, Any]) -> None:
        with lock:
            with trials_path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(record, ensure_ascii=False) + "\n")
            state["completed"] += 1
            state["errors"] += bool(record.get("error"))
            state["cost"] += record.get("cost_usd") or 0.0
            if state["completed"] % FIXTURE_CHECK_EVERY == 0:
                check_fixtures()
            if spec.progress and (state["completed"] % PROGRESS_EVERY == 0 or state["completed"] == len(pending)):
                print(
                    f"  [{state['completed']}/{len(pending)}] trials done, cost so far "
                    f"US${state['cost']:.4f}, errors {state['errors']}",
                    file=sys.stderr,
                    flush=True,
                )

    awake = None
    try:
        awake = keep_awake(spec.keep_awake and not manifest["any_simulated"] and bool(pending))
        manifest["keep_awake"] = session["keep_awake"] = "caffeinate -i" if awake is not None else None
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if spec.progress:
            watchdog.start()
        with ThreadPoolExecutor(max_workers=max(1, spec.workers)) as pool:
            in_flight: set[Future[dict[str, Any]]] = set()
            for plan in pending:
                if state["stopped"]:  # a failed fixture check
                    break
                if spec.max_usd is not None and state["cost"] >= spec.max_usd:
                    state["stopped"] = f"budget of US${spec.max_usd} reached"
                    break
                in_flight.add(pool.submit(run_one, plan))
                if len(in_flight) >= max(1, spec.workers):
                    finished, in_flight = wait(in_flight, return_when=FIRST_COMPLETED)
                    for future in finished:
                        record_done(future.result())
            for future in in_flight:
                record_done(future.result())
    finally:
        watchdog.stop()
        release(awake)
    check_fixtures()  # and once more at the end

    tool_executor = executors.get("tool")
    outcome = {
        "status": "stopped" if state["stopped"] else "complete",
        "stopped_reason": state["stopped"],
        "finished_at_utc": _iso(datetime.now(UTC)),
        "n_trials_completed_this_session": state["completed"],
        "n_trial_errors_this_session": state["errors"],
        "cost_usd_this_session": round(state["cost"], 6),
        "source_live_requests": tool_executor.live_requests if tool_executor is not None else 0,
    }
    session.update(outcome)
    manifest.update(outcome)  # the top-level fields describe the latest session
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out
