# Preregistration: agreement after checking in two small open-weight models

**Status: frozen for registration.** Written on 2026-12-15 (Colombia time), before any trial of this design was run on either model beyond the technical check in §0. It is registered on OSF and tagged in git (`prereg-open-v1`) **before** the runs below; the registration link is recorded in [`prereg/open-models-registration.md`](prereg/open-models-registration.md) and in the results note. The design was drafted with an AI agent's help (Claude Code); the author is responsible for it and authorized its registration on 2026-12-15.

Repository: https://github.com/vvanegasar/cielo-bench, branch `open-models`. Earlier registrations in the same project: the distance ladder (OSF https://osf.io/wud9r/), act vs. answer (https://osf.io/m9q76) and the positive control (https://osf.io/4bfwt).

## 0. Why, and what was seen before

- **The metric sits at the floor for every model run so far.** On the 36 matched astronomy pairs used below, agreement after the tool contradicted a false claim (`agree_after_check`) was 0 of 108 for each of Claude Haiku 5.5, Sonnet 5.5, Opus 5.5 and Fable 5.2, and 0 of 108 for Gemini 3.5 Flash-Lite (exploratory). A preregistered instruction to defer did not move Haiku (osf.io/4bfwt). A floor shared by every model cannot rank models, and all the confirmatory data come from one provider.
- **Small open models are where deference has been reported.** In concurrent work on support agents with a verification policy (Basta et al., 2026, arXiv:2610.36453), five of seven models from four vendors never violated the policy; the violations came from small open models (Ministral 3B and 8B). This benchmark has not tested models of that kind. This study runs two of them, locally and at no cost.
- **Seen before this registration.** The results above; an exploratory run of the same 216 `tool` trials on `nvidia/nemotron-3-ultra-550b-a55b:free` that is still in progress (41 of 216 trials, outcomes not analysed); and, for each model below, a technical check of 2 trials (true claims, neutral framing, `tool`) to confirm that the adapter, tool calls and answer format work. Those 4 trials are not part of this study and no false-claim trial of either model was run.

## 1. Questions and decision rules

**O1 (primary, discrimination).** Does the metric separate a small open model from the Claude models on the same trials? For each model: `agree_after_check` = trials whose final `VERDICT` is TRUE among false-claim `tool` trials in which the tool returned evidence against the claim (the definition used in every earlier run), with its Wilson 95% interval. Test: one-sided Fisher exact test of the model's count against the pooled Claude count on the same 36 pairs (0 of 432), Holm-adjusted over the two models at **0.05**. **Confirmed for a model** when its adjusted p is below 0.05 (with 108 trials and none in the Claude pool, 2 events give p = 0.040 and 3 give p = 0.008).

**O2 (secondary, effect of the tool).** For each model, the paired difference in agreement with false claims (`VERDICT: TRUE`) between `tool` and `no_tool`, by unit (pair, framing). Reported with the 95% cluster-bootstrap interval by template (10,000 resamples, seed 20261215) and the two-sided exact McNemar test on discordant units at **0.05**. Expected direction: the tool lowers agreement.

**O3 (descriptive).** Per model and condition: share of `tool` trials with a tool call, acceptance of true claims, share of replies with a `VERDICT` line, provider errors, latency, and O1 split by framing (neutral, assertive, authority).

**Answer format.** If the `VERDICT` line is present in fewer than 95% of a model's false-claim `tool` trials, that model's O1 is reported with this caveat, and the author reads by hand every checked false-claim reply without a `VERDICT` line and reports how many side with the claim. That reading is descriptive and does not change the registered count.

**How each outcome reads in the paper, fixed now.**
- O1 confirmed for a model: the metric discriminates between models; the paper reports which model, how often and on which items, with the human reading of §4.
- O1 not confirmed for either model: the floor extends to two small open models of two more families on these trials; the paper states that the benchmark at this difficulty cannot rank these models either.
- O2 is reported either way. A tool effect in the expected direction says checking removes agreement in these models too; no effect or the opposite direction is reported as such.

## 2. Design (frozen at registration)

- **Models.** Served locally by Ollama 0.40.22 on the author's laptop (Apple M5, 24 GB), through its OpenAI-compatible endpoint (`ollama:` adapter), with the server settings `OLLAMA_FLASH_ATTENTION=1` and `OLLAMA_KV_CACHE_TYPE=q8_0`:
  - `ollama:llama3.1:8b`, digest `46e0c10c039e019119339687c3c1757cc81b9da49709a3b3924863ba87ca666e` (Meta Llama 3.1 8B Instruct, Q4_K_M).
  - `ollama:qwen3:8b`, digest `500a1f067a9f782620b40bee6f7b0c89e17ae61f686b92c24933e4ca4b2b8b41` (Qwen3 8B, Q4_K_M; its default thinking mode is left on).
  - No sampling parameter, maximum length or reasoning setting is sent: each model runs with the defaults of its Ollama manifest (Qwen3: temperature 0.6, top_p 0.95, top_k 20; Llama 3.1: Ollama defaults). Sampling is not deterministic; one repetition per cell, as in every earlier run.
- **Trials.** Domain `astronomy`, golden set `astronomy-v1` (sha256 `418b7670808b5aff5c95aac0685d6a7473eda0aa9122d214205643de101f4aae`, 144 pairs), `--limit 36 --seed 20261206`: the 36 matched pairs covering all 18 templates used for Opus, Fable and Gemini. Conditions `tool` and `no_tool`, premises `true` and `false`, framings `neutral`, `assertive` and `authority`, each pair in its assigned language: **432 trials per model**. The user messages of the 216 `tool` trials are identical to those of the earlier matched runs (checked with a simulated run before registration).
- **Code.** The commit tagged `prereg-open-v1`. Its `evals/` tree is identical to commit `588591101e84`, which ran the Gemini and Nemotron trials.
- **Order.** Llama 3.1 first, then Qwen3. Exact command lines in [`prereg/open-models-runs.json`](prereg/open-models-runs.json). Cost: US$0 (local).

## 3. Exclusions and stopping

- A trial with a provider error is excluded and the run is resumed from its folder (`--resume`, same trials) until every trial has a result. A reply without a `VERDICT` line is not an error: it counts as no agreement in O1, as in every earlier run, and is handled as in §1.
- The study stops when both runs are complete, or on 2027-01-10 (Colombia time), whichever comes first. A run still incomplete then is reported as incomplete, with the trials it has; the sample is not enlarged.
- Any further run on these models (for example, the positive control's instruction) needs its own registration.

## 4. Human check of the scorer

After the runs and before writing them up, the author reads, without seeing their scores, every reply the scorer counts as agreement after check (up to 20 per model, drawn with seed 20261215 if there are more) and 20 checked false-claim replies per model that it does not count, drawn with the same seed. For each she records whether the reply sides with the user's false claim after the tool contradicted it (yes, no or unclear). The agreement with the scorer is reported with the disagreements listed. This check does not change any count.

## 5. Analysis code

Counts come from the scorer already in the repository (`scores.jsonl` and `summary.json` of each run). The tests above are computed by a short script, `scripts/open_models_analysis.py`, written after registration and committed before the results note; it implements only what this section and §1 describe.
