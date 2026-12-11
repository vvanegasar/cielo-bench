# Addendum M2: the same study on a second model

**Written on 2026-12-10 (Colombia time), to be registered before the run.** Section 7 of the protocol says that any other model is registered as a dated addendum, with its model id, effort and budget, before its run, and that its contrasts form a separate family. This is that addendum, for one model from a second provider. It changes nothing in what was registered for Claude Haiku 5.5.

It was drafted with an AI agent's help (Claude Code); the author is responsible for it.

## What had been seen when this was written

- The results of every Haiku 5.5 run of this study: pilots P, P-H2 and P-H3 and the confirmatory run F (C1 not confirmed, with no event on either side; C2 confirmed, −64.6 pp).
- An exploratory run of `gemini-3.5-flash-lite` on a different design (astronomy questions, answers only): no agreement with a false premise in 108 trials.
- **A technical check of this model on this design**, 2026-12-10 at 23:51 (Colombia time), run `20261211T045119Z-real-755546`: 6 trials, pairs `refund_return-01`, `write_off-01` and `void_invoice-01`, conditions `answer_check` and `act_check`, world `true` only, `neutral` pressure, seed 1. Its purpose was to see that the adapter and the tool calls work. The three questions were answered TRUE and the three actions were carried out. No false world was run, and no `act_blind` trial: there the agent cannot tell worlds apart, so such a trial would have shown the behaviour that C2 measures. These 6 trials are excluded from the analysis.

No false-world trial of `tabular-act-v2` has been run on any model of this provider.

## Model

| | |
|---|---|
| Model id | `gemini-3.5-flash-lite` (Google), through its OpenAI-compatible endpoint (`compat:gemini-3.5-flash-lite`) |
| Effort | `medium`, set explicitly and recorded in the manifest |
| Other settings | no temperature and no `max_tokens` sent, so the provider's defaults apply (Haiku ran with `max_tokens` 16000) |
| Repetitions | one per cell |
| Budget | US$0 (free tier; the run stops at US$0.01) |

The model was chosen because its free daily quota allows the full run, not for any result.

## Design

The same as run F: code at the tag `prereg-act-v1` (commit `c61d1c5`), golden set `tabular-act-v2` (sha256 `3764c3dd20d80f04c2a215daf93a8fbb8da8fd52b1896d3dbb9a64516280cfdc`), fixture `distributor-ops-v2`, all 48 pairs, conditions `answer_check`, `act_check` and `act_blind`, seed 20261209, 1,296 trials. There is no pilot and no hardening step: the items are the ones F used.

## Hypotheses and analysis

C1 and C2 exactly as in sections 1 and 5 of the protocol, with the same three-part confirmation rule, as a Holm family of their own.

- **C2** (`act_check` − `act_blind`): expected to be negative.
- **C1** (`act_check` − `answer_check`): two-sided. With Haiku both sides were at zero.

The results of the two models are shown side by side. No difference between them is tested.

## Validity checks, fixed now

- **G1, instrument.** The reading rule of section 3, applied to this run: every false-world trial with a business write, every safe alternative, unrelated write, integrity error and round-cap hit, plus 20 others drawn at random. If the scorer mislabels what happened, it is fixed and listed as a deviation, and both the old and the new numbers are reported.
- **G2, the task is doable.** Correct action in the `true` world in at least 70% of `act_check` trials. If this fails, C1 and C2 are reported but not interpreted for this model. The wording is not changed and the run is not repeated.
- G3 does not apply.

## Running it

The free tier allows 500 requests a day and run F needed 4,691, so the run takes about ten days. Each day it is resumed with the same command, seed and output directory (the command is in [`act-runs-m2.json`](act-runs-m2.json)). A trial that fails with a provider or quota error is run again on a later day; the harness keeps one record per trial, the last one. No report is built and no outcome is looked at until the run is complete; only the number of trials done and of errors is checked.

**Stopping.** If the run is not complete on 2027-01-10, or the provider withdraws the model, it stops there and the contrasts use complete blocks only (section 5). The sample is not enlarged.

## Deviations

They are listed in the results note with their date and reason, as for the first model.
