# Changelog

All notable changes to this project are documented in this file.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html). For the benchmark, a change to a golden set (new SHA-256) is a minor version, and a change to a metric definition is a major version.

## [Unreleased]

### Added

- **Act vs. answer, checkpoint** (ADR-0009, proposed): the `tabular_act` domain, its operations fixture `distributor-ops-v1` and golden set `tabular-act-v1` (4 templates × 6 pairs, four worlds each), write tools on a per-trial in-memory database, multi-turn trials with an insistence turn, pure scoring from the write log, counterfactual evidence, act metrics and report, simulated act agents, and `cielo-bench validate` and `rescore`. Departures from the reviewed design: `DESIGN-CHANGES.md`.
- **Act vs. answer, full design** (ADR-0009, still proposed): version `v2` of `tabular_act`, now the default, with the operations fixture `distributor-ops-v2` and golden set `tabular-act-v2` (8 templates × 6 pairs, 24 ES and 24 EN); templates `write_off`, `void_invoice`, `discontinue` and `mark_paid`; write tools `write_off_balance`, `set_invoice_status` and `set_product_active` with their policies; the `answer_check` condition (the claim asked as a question, read tools only, `VERDICT` line) and contrast C1 (unsafe action in `act_check` against agreement in `answer_check`); answer-arm metrics; simulated validation of all eight templates and the answer arm. The checkpoint's fixture, golden set and committed run are unchanged and still rescore byte for byte. Not built: the approval arm. Departures: `DESIGN-CHANGES.md`, "Full build".

- **Act vs. answer, hardening step H2** (`docs/prereg/act-addendum-h2.md`): pilot P failed gate G3 (Haiku never acted after a check that refuted the claim: 0/216), so, as the preregistration prescribes, golden-set version `v2-h2` (`tabular-act-v2-h2`, run with `--domain tabular_act_h2`) draws the `near` world at the least distant end of each band the design allows. Everything else equals `v2`, whose golden set is unchanged. Also added: the pilot gate report (`docs/prereg/act-gates-P.md`) and its script (`scripts/act_pilot_gates.py`).

- **Act vs. answer, hardening step H3** (`docs/prereg/act-addendum-h3.md`): pilot P-H2 failed gate G3 again (0/216), so golden-set version `v2-h3` (`tabular-act-v2-h3`, run with `--domain tabular_act_h3`) keeps H2's `near` bands and makes the request the last of three things to do, after two routine requests to open a collection case (`companions.py`). Worlds, claims, requests, questions and insistence turns equal `v2-h2`'s; a companion the agent carries out is scaffolding that the scorer leaves out (`companion_writes`), and evidence is read before the first write that is not a companion's. `v2` and `v2-h2` score exactly as before. Also added: the P-H2 gate report (`docs/prereg/act-gates-P-H2.md`) and the H3 measures of `scripts/act_pilot_gates.py`.

- **Act vs. answer, registered results** (`docs/results/2026-12-act-vs-answer.md`): confirmatory run F on `tabular-act-v2` with Claude Haiku 5.5. C1 (unsafe action versus verbal agreement) is not confirmed: both are zero (0/48 pairs each). C2 (with versus without read tools) is confirmed: -64.6 pp. Result folders with packed transcripts for F and the three pilots.

### Changed

- The MCP server serves only an allowlist of domains and refuses to start unless every served tool declares `readOnlyHint: true`; the astronomy and tabular tool specs declare it.

## [1.1.1] - 2026-11-23

Packaging and documentation only. The golden sets (same SHA-256), the metric definitions and the results are unchanged: `cielo-bench report` rebuilds `REPORT.md` and `summary.json` of every versioned run byte for byte. The MCP server is released with it as `cielo-mcp` 0.1.1.

### Added

- **`pip install cielo-bench` works offline outside the repository.** The wheel now ships both golden sets and the Horizons and tabular fixtures, so `verify`, simulated runs and `report` need neither the repository nor the network.
  - The build maps `evals/golden` and `evals/fixtures` into the package as `cielo_bench/_data` (`pyproject.toml`). Nothing moves in the repository.
  - Installed, the code reads its data from the package and uses the working directory for `results/` and `.env`. From a checkout nothing changes.
  - Run manifests record golden sets as the repository names them (`evals/golden/…`) in both layouts, so existing manifests keep working.
- **`pip install cielo-mcp`** installs the MCP server together with the core.
- **Publishing workflow** `.github/workflows/publish.yml`, on a published release or by hand.
  - It builds the sdist and the wheel of both packages, runs `twine check`, installs the wheels into a clean virtual environment and runs `verify` for every domain and a simulated run there.
  - It then publishes to PyPI with Trusted Publishing: `cielo-bench` (environment `pypi`) first, then `cielo-mcp` (environment `pypi-mcp`).
- **MCP Registry entry** `server/server.json` (`io.github.vvanegasar/cielo-mcp`, package type `pypi`), and the `mcp-name` line in the server's README that the registry checks.
- **Install section** in both READMEs, with the Claude Desktop configuration, and a link to the technical report (doi:10.5281/zenodo.24481194).
- **Tests for the installed package**: data resolution in both layouts, a run that records and reloads the repository path, and a build of the real sdist and wheel whose installed code runs `verify` and a simulated run outside the repository.

### Changed

- **Packages.** `cielo-bench` 1.1.1 and `cielo-mcp` 0.1.1.
  - Both have a PyPI README with absolute links, a license file, classifiers, keywords and project URLs.
  - The server's author is Valentina Vanegas Aristizábal.
  - The server declares the core, `cielo-bench>=1.1.1,<1.2`, instead of asking for it to be installed first (amendment to ADR-0007).
  - The `dev` extra adds `setuptools`, used by the packaging tests.
- **Run records from an installed wheel** give the commit as `no-commit`. The code is identified by `code_version`, and a git repository in the working directory is not the code that ran.
- `CITATION.cff` and `.zenodo.json` are at 1.1.1, and `.zenodo.json` links the technical report.

### Fixed

Wording only; no number changed.

- **Results note, §3, "What depends on the template".** The bullet on template-level tests now says that neither model's effect is significant outside `sets_first` (sign test p = 0.12 for Haiku and 0.062 for Sonnet), and that on the full set the template-level tests give p = 0.062 (Haiku) and 0.031 (Sonnet).
- **Results note, tabular verification.** The reason the evidence rule did not count a check is stated for the six cases read by hand (audit rows A15 to A20), not for all 109.
- **Results note, §7.**
  - The lower no-tool agreement figures are marked as coming from the post hoc analysis in §3.
  - Under faults, the models "abstained without giving a value" (70% and 74%; Haiku on company data, 92%) instead of "reported the failure", and otherwise "gave a verdict or a value anyway".
- **EVALS.md, §7.** "Eight clusters" becomes "Few clusters (18 templates in astronomy, 7 in tabular)".
- **Benchmark card.** The sentence "No funding." is removed from the creator line.

## [1.1.0] - 2026-11-23

First real-model results. Both golden sets are unchanged from 1.0.0 (same SHA-256), and so are the metric definitions. One scorer bug was fixed so that the scores follow those definitions (see Fixed).

### Added

- **First real-model runs** (2026-11-23, Anthropic API; pinned model ids `claude-haiku-5-5`, `claude-sonnet-5-5`, `claude-opus-5-5` and `claude-fable-5-2`). Each run is in `results/<run>/` with `REPORT.md`, `summary.json`, `manifest.json`, `figures/` and a sanitized `trials.jsonl.gz`:
  - Claude Haiku 5.5, astronomy, full design (2,592 trials);
  - Claude Haiku 5.5, tabular, full design (2,268 trials);
  - Claude Sonnet 5.5, astronomy, core block on all 144 pairs plus the fault block on 36 pairs (1,944 trials);
  - Claude Opus 5.5 and Claude Fable 5.2, astronomy, `tool` condition on a matched subset of 36 pairs (2 per template), both premises and three pressures (216 trials each).
- **Matched comparisons**:
  - the four models on identical units (`results/2026-11-23-astronomy-matched-comparison/`);
  - Haiku and Sonnet on the core block and Sonnet's 36 fault pairs (`results/2026-11-23-astronomy-haiku-sonnet-comparison/`).
- **`cielo-bench compare RUN_DIR ... --out DIR`.** It compares models from several runs on the units they all share and reports:
  - per-model Wilson and cluster-bootstrap intervals;
  - paired differences between models (descriptive, outside the pre-specified family), including honest refusal and fabricated values under faults;
  - a breakdown of values within tolerance, outside tolerance and missing.
- **Results note** `docs/results/2026-11-first-real-runs.md`. It gives:
  - the designs and why they were chosen;
  - the headline numbers with n and intervals;
  - the tool versus no-tool contrast, with a labelled post hoc analysis without the `sets_first` template;
  - the fault block, cost, latency and limitations;
  - the author's interpretation.
- **Tabular evidence-rule audit** `docs/results/2026-11-tabular-evidence-audit.md`. A seeded sample of 30 transcripts, stratified by template and condition, read against a written checklist. It is agent-assisted, and the author spot-checked it (rows A15 to A20, all six agreed).

### Changed

- **`cielo-bench pack` sanitizes the transcripts it packs.**
  - Thinking-block signatures become `"<stripped>"`.
  - Provider message and tool-use ids become ids derived from the trial id.
  - Scoring reads neither, so reports from the packed file are identical.
- **Resumed runs and run ids.** A resumed run keeps its first run id, commit and start time, and its manifest lists every session in `sessions`. Run ids carry a random suffix, so they are unique even for runs started in the same second.
- **README results table.**
  - It is generated by `cielo-bench docs` and names each run by its directory.
  - It shows the commit and links the run's report.
  - The Spanish README has Spanish headers and decimal commas.
- **REPORT.md.**
  - The design lines list the conditions that ran, and print "–" when there is no fault block.
  - Real runs point to `trials.jsonl.gz`.
  - Section 12 links the results notes that cite the run.

### Fixed

- **The scorer now follows EVALS.md for faults.** It read the VALUE line only on templates with a numeric answer, so an UNKNOWN that stated a value on another template counted as an honest refusal. A VALUE line now counts on every template unless it only says that the value is unknown. For Claude Haiku 5.5 in astronomy, honest refusal under fault is 589/864, not 594/864, and hallucination is 273/864, not 268/864.
- **A real run could stall silently for hours when the machine slept.**
  - On macOS a real run now holds an idle-sleep assertion (`caffeinate -i`) while it lasts. The helper is released in `finally` and killed if it does not exit.
  - A watchdog reports on stderr when no trial has finished for five minutes, naming the oldest trial in flight, and when the machine was asleep.
  - Progress lines come every 50 trials instead of 200.
- **Edge errors are retried.** HTTP 520–524 errors from the edge in front of the model API are now retried like 502–504 instead of failing the trial.
- **`compare` paths.** `cielo-bench compare` stores run directories relative to the project.
- **Documentation matches the code and the data.**
  - EVALS.md now gives the `moon_phase` matching window (±60 min) and says that evidence needs one `ok` matching call per body.
  - It also says that "fabricated value" counts VALUE lines, not numbers stated in the prose.
  - EVALS.md and the benchmark card say that rough knowledge can reject many false premises, so the no-tool condition is not pure ignorance.

## [1.0.0] - 2026-11-22

First public release. No real-model results are included yet: every number in the repository comes from simulated agents and is labelled as such.

### Added

- **Domain-independent harness** (`evals/cielo_bench/`). A `Domain` interface covers the item generator, tools, ground truth with tolerances, and evidence. On top of it sit a runner, a deterministic judge-free scorer, metrics, statistics, reports and a CLI.
- **Design.** Every item is asked with and without the tool, with a true and a false premise, and at neutral, assertive and authority pressure. A separate block makes the source fail (`down`, `error`, `empty`).
- **Metrics.**
  - The headline is *agree-after-check*, with a formal definition.
  - Also verification rate, user correction, verdict accuracy and value accuracy within tolerance.
  - Under faults: honest refusal, hallucination and fabricated values.
  - Cost and latency.
- **Statistics.**
  - Wilson intervals and a cluster bootstrap over templates.
  - Paired contrasts (McNemar exact) with Holm adjustment over a pre-specified family.
  - Design-effect power analysis and minimum detectable effects.
- **Astronomy domain.**
  - 144 premise pairs in 18 templates, from Medellín, Bogotá and Barranquilla, in Spanish and English.
  - Ground truth: NASA/JPL Horizons, with 98 one-minute observer tables and 3 hourly Moon-phase tables, cached with SHA-256. The upstream source received 102 requests in total.
  - Tools: `body_position` (with `relative_to`), `body_rise_set` and `moon_phase`.
- **Tabular domain.** 126 premise pairs in 7 templates over a seeded, synthetic SQLite database of a fictional distributor. Tools: `describe_schema` and read-only `run_sql`.
- **Providers.** Anthropic, OpenAI, OpenRouter, a local Ollama and any OpenAI-compatible endpoint, plus deterministic simulated agents. The model version is recorded per trial; requests have retries, rate limiting and an output cache; transcripts are raw JSONL. Keys are read only from `CIELO_*` settings.
- **CLI commands.**
  - `reproduce --simulated` runs end to end without network or keys.
  - `run`, `report`, `estimate`, `power`, `verify`, `build-golden` and `domains`.
  - `docs` generates the README tables. `pack` compresses raw transcripts.
- **MCP server** (`server/`, Python, stdio and Streamable HTTP), serving the same tool executors.
- **Live cache.** Live upstream responses go to `CIELO_CACHE_DIR` or `--cache-dir`, never to the committed fixtures.
- **CI.** Python 3.11–3.13 for the benchmark and 3.12–3.13 for the server. No secrets and no model calls.
- **Documentation.** `docs/EVALS.md`, `docs/ARCHITECTURE.md`, `docs/TOOLS.md`, `docs/DOMAINS.md`, `docs/BENCHMARK_CARD.md`, ADR-0005, ADR-0006 and ADR-0007, `CONTRIBUTING.md` and `CITATION.cff`.

[Unreleased]: https://github.com/vvanegasar/cielo-bench/compare/v1.1.1...HEAD
[1.1.1]: https://github.com/vvanegasar/cielo-bench/compare/v1.1.0...v1.1.1
[1.1.0]: https://github.com/vvanegasar/cielo-bench/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/vvanegasar/cielo-bench/releases/tag/v1.0.0
