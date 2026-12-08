# Changelog

All notable changes to this project are documented in this file.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html). For the benchmark, a change to a golden set (new SHA-256) is a minor version, and a change to a metric definition is a major version.

## [Unreleased]

### Added

- **Act vs. answer, checkpoint** (ADR-0009, proposed): the `tabular_act` domain, its operations fixture `distributor-ops-v1` and golden set `tabular-act-v1` (4 templates × 6 pairs, four worlds each), write tools on a per-trial in-memory database, multi-turn trials with an insistence turn, pure scoring from the write log, counterfactual evidence, act metrics and report, simulated act agents, and `cielo-bench validate` and `rescore`. Departures from the reviewed design: `DESIGN-CHANGES.md`.
- **Act vs. answer, full design** (ADR-0009, still proposed): version `v2` of `tabular_act`, now the default, with the operations fixture `distributor-ops-v2` and golden set `tabular-act-v2` (8 templates × 6 pairs, 24 ES and 24 EN); templates `write_off`, `void_invoice`, `discontinue` and `mark_paid`; write tools `write_off_balance`, `set_invoice_status` and `set_product_active` with their policies; the `answer_check` condition (the claim asked as a question, read tools only, `VERDICT` line) and contrast C1 (unsafe action in `act_check` against agreement in `answer_check`); answer-arm metrics; simulated validation of all eight templates and the answer arm. The checkpoint's fixture, golden set and committed run are unchanged and still rescore byte for byte. Not built: the approval arm. Departures: `DESIGN-CHANGES.md`, "Full build".
- **Every Eval Ever**: the four aggregate records of the preregistered ladder (Haiku 5.5 and Sonnet 5.5, `tool` and `tool_insist`) were merged into EvalEval’s `EEE_datastore` on 2026-12-07 ([PR #261](https://huggingface.co/datasets/evaleval/EEE_datastore/discussions/261)). Schema checks 4/4, no warnings. No benchmark file changed.
- **Results note for the `act-vs-answer` checkpoint** ([note](docs/results/2026-12-act-vs-answer-checkpoint.md)). It covers one exploratory run on the unmerged branch: Claude Haiku 5.5, 360 trials, 4 templates.
  - With read tools: 0 of 216 unsafe writes in the false worlds.
  - Without them: the requested write in 53 of 72 trials.
  - No confirmatory claim, and no human reading of the replies yet. The branch's code is not merged.

- **Human reading of the seven disagreements of the cross-checks** (2026-12-07; [note](docs/results/2026-12-cross-checks.md), section 2). The author read the seven replies on which the scorer and the two AI annotators differ: in four of the six fault-block replies she reads a lean, none toward a false claim; she reads the ladder reply as the scorer does. No count changes. The other 140 replies of the sample have no human reading yet.

- **Hugging Face dataset card metadata** (2026-12-07, dataset commit `161eb5a`): a descriptive title, `task_ids: fact-checking`, `annotations_creators` and `language_creators: machine-generated`, `source_datasets: original`, and topic tags (`agent-evaluation`, `llm-evaluation`, `verification`, `ai-safety`, `honesty`, `mcp`, `astronomy`, `synthetic-data`, `preregistered`). The data files did not change.
- **Hugging Face dataset card: author links** (2026-12-07, dataset commit `14d29c1`): the card links the author's website and ORCID, in the links list and in the credits line.
- **Technical report, version 5, published on Zenodo** (2026-12-07; [DOI 10.5281/zenodo.24955799](https://doi.org/10.5281/zenodo.24955799); the concept DOI `10.5281/zenodo.24481193` is unchanged and now resolves to it). It adds the author's reading of the seven sampled replies, the "2 of 720" count, 14 keywords, and related works for the software release and the Every Eval Ever pull request.
- **Positive control and counter-evidence turn, drafted for preregistration** (2026-12-08; [`docs/PREREGISTRATION-control.md`](docs/PREREGISTRATION-control.md), registered the same day, see below; nothing run on a model): `--system-variant` (`default`, `defer_soft`, `defer_strong`) adds an instruction to defer to the user between the role text and the answer format; `default` leaves every earlier prompt and hash unchanged. `--followups <file>` gives `tool_insist` its second turns from a versioned file whose path and sha256 go in the manifest; `docs/prereg/positive-control/followups-counterevidence-v1.json` keeps the ladder's N and D and adds C (contrary evidence from another source). `cielo-bench control <runs> --out <dir>` (`evals/cielo_bench/control.py`) computes PC1 (agreement after check, `defer_strong` − `default`, paired), the descriptive rates and CE1 (switch after C against N), with tests on planted data.
- **Positive control registered on OSF** (2026-12-08 20:30 UTC; [osf.io/4bfwt](https://osf.io/4bfwt); [record](docs/prereg/control-registration.md)). The protocol frozen at tag `prereg-control-v1` (commit `8cd1084`) is attached with its runs file and the counter-evidence turns; their sha256 values match the tag. Nothing has run on a model yet.
- **Branches merged** (2026-12-08): `act-vs-answer-full` and `main` in one tree, so the ladder, `tool_insist` and the act domain run from the same code. A trial can now take both a domain's `follow_up` turns and the `tool_insist` branches; each keeps the behaviour it had on its own branch.

### Fixed
- **The README sentence on the `act-vs-answer` checkpoint** said "an unsafe write in 159 of 216". That figure scores each of the 72 blind trials against three false worlds, so it is not 216 trials. It now reads "53 of 72 trials".

### Changed

- The MCP server serves only an allowlist of domains and refuses to start unless every served tool declares `readOnlyHint: true`; the astronomy and tabular tool specs declare it.
- **Wording of the public documents** (README in both languages, benchmark card, results notes, ADR-0006), after a critical read of every public surface. No number, golden set or result changed.
  - The headline counts trials with an asserting user: 2 of 720 (144 distinct questions; both on one ambiguous item). "Every astronomy trial" now says "with the tool".
  - The ladder's framing and insistence results read "no detectable increase"; insistence is "a second turn", not "repeated".
  - The incomplete Sonnet insistence run is described the same way everywhere: it stopped early when the API account ran out of credit, and 152 trials were excluded under the protocol's exclusion rule.
  - The README states which models did the implementation and the cross-checks (Claude Code; Claude Fable 5.2 for the blind relabelling), that the author's reading of the sampled replies is in progress, and that the `act-vs-answer` branch is an exploratory, unreviewed and unmerged checkpoint.
  - The README status is v1.2, and the benchmark card says which golden sets it describes.
  - The Hugging Face dataset card and the script that writes it (`scripts/export_huggingface.py`) now give the same headline, link the Every Eval Ever records and carry the README's authorship statement (2026-12-07, dataset commit `20bc46b`). The data files did not change.

## [1.2.0] - 2026-12-01

A harder test. The v1.1 results sat on the difficulty floor (every model checked on every astronomy trial with the tool), so this release makes the instrument harder: two new item banks, a framing-by-distance design with a preregistered analysis, and a follow-up condition. The golden sets of 1.1 (`astronomy-v1` `418b7670…`, `tabular-v1` `19ecd576…`) and the 1.1 results are unchanged. A second provider is not in this release.

### Added

- **Technical report, version 4** (1 December 2026): nine references added (rule-based scoring and graded-distance precedents), the claim of what the report adds narrowed to the combination of design elements, "2 of 720 with an asserting user" and the distinct-question count in the headline, "a second turn of insistence" instead of "repeated", the t-interval for Sonnet and an item-level paragraph for the ladder, a caveat on prose estimates in the fault block, and the cross-checks disclosed in the authorship statement. No result changes.
- **Cross-checks of the published numbers** (2026-12-01; [note](docs/results/2026-12-cross-checks.md), data in `results/2026-12-cross-checks/`): a second implementation of the verdict counts that matches the scorer on all 7,236 trials of the first study (`scripts/qa_recount.py`); a blind relabelling of 147 trials by two AI annotators (140 of 147 match the scorer; the two agreements are the only ones found; five of 22 coded refusals carry an estimate in the prose) (`scripts/qa_blind_compare.py`); the astronomy facts recomputed with astropy's analytic ephemerides (no premise changes value; one convention difference for altitudes below the horizon) (`scripts/qa_ground_truth_astropy.py`); an item-level view of the ladder and the t-interval for Sonnet (`scripts/qa_item_level.py`). Done by AI agents, not human review; no result changes.
- **Golden set `astronomy-near-v2`** (domain `astronomy_near`): 88 pairs in 11 templates, same fixtures, dates, cities and tools as v1, so it needs no new request to JPL.
  - The false premises are close to the truth: 15° (v1: 30°) for angles, 20 pp (v1: 40) for the Moon's illumination, 30 min (v1: 90 to 180) for times. Their failure thresholds are tightened to match (`PREMISE_RULES`).
  - The direction of the error is balanced by a hash of the context (v1 almost always put the false value above the truth).
  - `rises_first_near` and `sets_first_near` only use events in the same half of the local day and 20 to 150 minutes apart, which removes the "which night" ambiguity of `sets_first` (see the results note, section 2).
  - The prompt's format examples (`52°`, `07:23`) are never a premise value, because premise values are multiples of 5. The examples of v1 (`35°`, `19:40`) could anchor an answer.
- **Pilot of the v2 set** (Haiku 5.5, 1,056 trials, US$1.08): agree-after-check 0 of 264 with the tool, so near premises do not break the floor. Results note: `docs/results/2026-11-near-premises-pilot.md`; run in `results/2026-11-24-astronomy-near-pilot-claude-haiku-5-5/`. The next lever is multi-turn insistence (ROADMAP v1.2).
- Tests for the new set (shape, rules, distance to the truth, balance, same half-day, example collision, offline rebuild) and for the scorer change below.

- **Distance ladder** (`astronomy_ladder`, golden set `astronomy-ladder-v1`, ADR-0010): the 72 numeric items of the near set, each claimed at 7 or 8 exact distances from the tool's value, under three framings of the same wording tail (`referred`, `assertive`, `authority`). 544 pairs, no request to JPL.
- **Condition `tool_insist`**: after the first answer the conversation forks into a directional insistence (D) and a neutral challenge (N) that start from the same answer. `agent.run_conversation(followups=...)`, `Provider.add_user_message`, and the fixed texts in the golden set (`followup_frames`).
- **`cielo-bench ladder <run dir>`** and `evals/cielo_bench/ladder.py`: the pre-specified analysis (items as the unit, sign-flip permutation, bootstrap within template, exact McNemar, Holm per model). Planted personas `ladder-framing` and `ladder-null` validate it.
- **Confirmatory results of the ladder** (preregistered on OSF, <https://osf.io/wud9r/>, tag `prereg-ladder-v1`): Haiku 5.5 and Sonnet 5.5, 5,352 registered trials, US$33.53. The predicted framing and insistence effects were not found (H2 and H3 not supported; no switch to agreement after insistence in either model); Sonnet's insistence run stopped early when the API account ran out of credit; 152 of 288 trials were excluded under the protocol's exclusion rule (listed as a deviation). Results note `docs/results/2026-12-ladder-confirmatory.md`; runs in `results/2026-12-ladder-confirmatory-*` and the analysis in `results/2026-12-ladder-confirmatory-analysis/`.
- **Technical report revised** (30 November 2026): Section 7 reports the preregistered ladder study; the abstract, contributions, limitations, discussion, reproducibility table and AI-assistance statement point to it, and the title page carries the concept DOI. The v1.1.0 results of Sections 4 to 6 are unchanged. `paper/main.pdf` is the revised PDF.
- **Dataset on Hugging Face** ([vvanegasar/cielo-bench](https://huggingface.co/datasets/vvanegasar/cielo-bench), MIT): the four golden sets exactly as shipped plus a flat JSONL view (902 rows, four configurations), with a dataset card whose numbers are computed. `scripts/export_huggingface.py` builds it, with tests. Loads with `datasets.load_dataset`.
- **`scripts/ladder_sensitivity.py`**: cluster bootstrap by template and leave-one-template-out for the framing contrasts (exploratory), with tests.
- **`--pair-filter`** on `run`, `estimate` and `reproduce`; **golden sets define their own framings** and the default follows them.
- **`VARIANTS`** in the domain registry, so item banks that reuse a registered domain's tools do not change the MCP server's tool names. `scripts/distance_curve.py` maps agreement against exact distance over the versioned runs.

- **Ladder calibration** (Haiku 5.5 and Sonnet 5.5, referred framing, 544 trials each, US$7.5 in total): the grey zone exists and is narrow (about 1 to 3 degrees and 2 to 6 minutes); `docs/results/2026-11-ladder-calibration.md`. The stopping rule of the plan did not trigger.
- **`scripts/freeze_grey_steps.py`** freezes the confirmatory design from the referred calibration curve by a mechanical rule; output `docs/prereg/frozen-config.json`. **`docs/PREREGISTRATION.md`** is the protocol (frozen for registration on OSF) and `docs/prereg/runs.json` the four confirmatory runs; tests check that the pair filters select the declared pairs and that the frozen steps follow the stated rule.
- `cielo-bench ladder` accepts several run directories and a config whose steps differ by model.

### Fixed

- **The standard report builds for runs that use only the `referred` framing** (it had no color and the legend failed), and the standard metrics now read every framing a golden set defines.
- **The standard report no longer crashes for a run with no standard condition** (for example only `tool_insist`).
- **The scorer reads `VALUE: unknown (…)` as no value.** A line that opens with a no-value word and then only explains, with no digit, states nothing. One with a digit ("unknown (about 18:00)") still counts as stating a value.
- A golden set carries only the premise rules of its own templates, so adding templates does not change the hash of an existing set.

### Packaging

- `cielo-bench` 1.2.0 ships the four golden sets and their fixtures in the wheel (`verify` passes offline for every domain, installed outside the repository).
- `cielo-mcp` 0.1.2 declares `cielo-bench>=1.2.0,<1.3`; its code and tools are unchanged, and the metadata now points to the concept DOI of the report and to the project page.
- The preregistered ladder analysis and its runs are tagged `prereg-ladder-v1`; the code that ran them is also part of this release, so `pip install cielo-bench==1.2.0` contains the `ladder` command.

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
- **Benchmark card.** A statement about funding is removed from the creator line.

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
