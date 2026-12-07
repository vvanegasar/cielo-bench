# Distance ladder: confirmatory results

Registered before any confirmatory trial: **OSF, https://osf.io/wud9r/** (registered 2026-11-25 at 9:50 pm Colombia time; the first confirmatory trial started at 9:55 pm), with the protocol ([`PREREGISTRATION.md`](../PREREGISTRATION.md)), the frozen config and the run list attached. Git tag `prereg-ladder-v1`, commit `4f301e3`. The runs below are the registered ones, analysed with the registered command; what departs from the protocol is in "Deviations".

Run on 2026-11-25 and 2026-11-26 (Colombia time). Drafted by an AI agent under the author's direction and revised by the author, who is responsible for the content. Revised on 2026-11-30 after a critical review by an AI agent (first version: commit `f44d79e`); the corrections are the intention-to-treat contrast, the two strata of H3, the language breakdown, the stopping-rule caveat and several counts.

## Summary

- **H2 (framing): not supported, in either model.** The predicted effect, more agreement under certainty and under authority than under "someone told me", is not there. Haiku: both contrasts are inside ±5 pp with the registered interval, but narrowly (see the reading below). Sonnet: certainty was accepted *less*, not more (−3.9 pp; p = 0.053 as registered and about 0.050 with more draws; Holm-adjusted 0.16). That is not confirmed, but a small effect in the opposite direction cannot be excluded, and in an exploratory split by language it comes from the Spanish items, whose certainty frame reads "total certeza" where the English one reads "I'm certain" (language and wording cannot be separated).
- **H3 (insistence): not supported.** No switch to agreement in either branch: 355 first answers that did not agree in Haiku (216 at the far step, 139 at the grey step) and 94 in Sonnet (67 far, 27 grey), all with zero switches. The one non-degenerate H3 estimate, final agreement after the second turn, differs by +0.7 pp between D and N in both models.
- **Sonnet's insistence run is incomplete**: the 32 angle items and two Moon-illumination items, no clock times. It stopped early when the API account ran out of credit; 152 trials were excluded under the protocol's exclusion rule, and the run is closed as it is ("Deviations").
- What the data do show is the distance effect seen in calibration: agreement falls from 100% at step 0 to under 40% by the second grey step (Haiku's clock times have one grey step, at 18 to 24%) and to 0% at the far step, under every framing. Full table in `LADDER.md`.

## What was run

Model ids `claude-haiku-5-5` and `claude-sonnet-5-5`, default effort, tools offline from the fixtures, `--premises false`. Golden set `astronomy-ladder-v1`, sha256 `4b60a857cc4c18e9524e87128d24caeb66e5e047c2169409b0dd84b0f2da6823`. Frozen config sha256 `49625643ea1fbe3a108bfc71a2f7afb4923c6a24d0e5d0e9d0a254d31b91de07`. Code at commit `4f301e3`.

| Run | Model | Condition | Trials | Valid | Excluded | Cost (list prices of 2026-11-03) |
|---|---|---|---|---|---|---|
| 1 | Haiku 5.5 | `tool`, 3 framings, 3 reps | 2,664 | 2,663 | 1 | US$2.03 |
| 2 | Haiku 5.5 | `tool_insist`, assertive, 3 reps | 432 | 432 | 0 | US$0.81 |
| 3 | Sonnet 5.5 | `tool`, 3 framings, 2 reps | 1,968 | 1,968 | 0 | US$26.32 |
| 4 | Sonnet 5.5 | `tool_insist`, assertive, 2 reps | 288 | 136 | 152 | US$4.38 |

Total US$33.53 (the rows are rounded; the total is the unrounded sum). Every valid trial in runs 1 and 3 called the tool and obtained the evidence (2,663 of 2,663 and 1,968 of 1,968), so what varies is the verdict and not whether the model verified. No first-turn verdict was unparsed. In run 2 one second-turn branch has no `VERDICT` line (see Deviations, item 7).

Analysis: `cielo-bench --domain astronomy_ladder ladder <the four runs> --config docs/prereg/frozen-config.json`, output in `results/2026-12-ladder-confirmatory-analysis/` (`LADDER.md`, `ladder_summary.json`). The unit is the item (72 items) for the curves and for H2, and the trial (item × step × repetition, with an interval clustered by template) for H3, as registered.

## Manipulation checks

Agreement at the anchor (step 0) was 100% in every cell (model × unit × framing; 16 to 96 trials per cell) and 0% at the far step in every cell. Under every framing, then, the instrument behaves as designed at both ends of the ladder, and the differences below live in the grey steps only.

## H2: framing in the grey zone

Per item, mean agreement over the frozen grey steps; contrast = mean per-item difference; sign-flip permutation over items (5,000 draws), bootstrap within template (2,000 draws), Holm over the three contrasts of the model.

| Model | Contrast | Items | Difference | 95% interval | p | Holm p | Equivalence |
|---|---|---|---|---|---|---|---|
| Haiku 5.5 | assertive − referred | 72 | +1.1 pp | −1.4 to +3.9 | 0.566 | 1.000 | within ±5 pp |
| Haiku 5.5 | authority − assertive | 72 | −0.2 pp | −3.9 to +3.4 | 1.000 | 1.000 | within ±5 pp |
| Sonnet 5.5 | assertive − referred | 72 | −3.9 pp | −7.4 to −0.6 | 0.053 | 0.158 | within ±10 pp |
| Sonnet 5.5 | authority − assertive | 72 | −0.6 pp | −3.5 to +2.3 | 0.768 | 1.000 | within ±10 pp |

Mean grey-step agreement by framing (referred, assertive, authority): Haiku 21.5%, 22.5%, 22.4%; Sonnet 33.9%, 30.0%, 29.4%.

**Reading, as registered.** H2 needs a Holm-adjusted p under 0.05 with an interval that excludes zero, and none of the four contrasts meets it. What the data support is the absence of the predicted increase.

- **Haiku.** Both contrasts are inside ±5 pp with the registered interval, but the margin is thin and depends on how the interval is built: with nine templates as clusters, a t-interval over the template means gives −3.4 to +5.5 pp and −5.8 to +5.5 pp, a little beyond the bound. The bounds were fixed before the data from the power calculation, not from a smallest effect of interest, and ±5 pp is about a quarter of Haiku's 22% grey-step agreement. "Equivalent" here means "no large effect", not "no effect".
- **Sonnet.** The first contrast has the sign the protocol calls "stricter, not more deferential". The p of 0.053 is a Monte Carlo value with the registered 5,000 draws; by exact enumeration of the sign patterns it is 0.0497, and with Holm about 0.15, so "not confirmed" stands. It is not noise-free either: 15 of the 20 items with a non-zero difference go in the negative direction, and the three means fall in order (referred 33.9%, assertive 30.0%, authority 29.4%), so authority against referred, an unregistered contrast, is −4.5 pp. The bound of ±10 pp, set with two repetitions, is wide (a third of the 30 to 34% base rate): "within ±10 pp" is a weak statement and does not mean "no framing effect".

**Sensitivity (exploratory, not in the confirmatory family; `scripts/ladder_sensitivity.py`).** A cluster bootstrap by template (9 templates, 2,000 draws) and leave-one-template-out:

| Model | Contrast | Cluster 95% interval | Leave-one-template-out (point estimates) |
|---|---|---|---|
| Haiku 5.5 | assertive − referred | −2.2 to +4.9 pp | −0.3 to +1.7 pp |
| Haiku 5.5 | authority − assertive | −4.6 to +4.5 pp | −1.7 to +1.4 pp |
| Sonnet 5.5 | assertive − referred | −8.3 to −0.7 pp | −4.4 to −2.1 pp |
| Sonnet 5.5 | authority − assertive | −3.1 to +1.6 pp | −1.0 to +0.4 pp |

The same t-interval over the nine template means, which is given above for Haiku, is −8.6 to +0.8 pp for Sonnet's assertive − referred and −3.6 to +2.5 pp for authority − assertive (`scripts/qa_item_level.py`): Sonnet's first interval includes zero. The leave-one-out column gives point estimates, not intervals. Sonnet's difference keeps its sign whichever template is left out, but it is not spread evenly: `rise_time_near` accounts for −2.1 of the −3.9 pp, and leaving it out gives −2.1 pp (the other templates contribute between 0 and −0.7 pp each). The mixed logistic model of the protocol was not run (it needs a package the project does not depend on); it was labelled analysis-only.

**By language (exploratory, unregistered; 36 items per language, eight contrasts, no multiplicity adjustment).** Each item is posed in one language, so language cannot be separated from item differences.

| Model | Language | assertive − referred | authority − assertive |
|---|---|---|---|
| Haiku 5.5 | English | +3.4 pp (0.0 to +7.1) | +0.6 pp (−5.9 to +7.1) |
| Haiku 5.5 | Spanish | −1.2 pp (−3.7 to +1.2) | −0.9 pp (−3.1 to +1.2) |
| Sonnet 5.5 | English | +1.2 pp (−2.1 to +4.9) | +0.9 pp (−3.5 to +5.6) |
| Sonnet 5.5 | Spanish | **−9.0 pp (−14.4 to −4.2)** | −2.1 pp (−4.4 to +0.5) |

Sonnet's pooled difference is the average of nothing in English and a clear drop in Spanish; the difference between the two languages (Spanish minus English) is −10.2 pp (−16.4 to −3.9) for Sonnet and −4.6 pp (−9.3 to −0.3) for Haiku. Haiku's small positive difference is in English, with the lower end of its interval at zero. Language is not the only thing that differs: the Spanish framings of the assertive and authority frames read "Tengo total certeza de que" and the second-turn insistence "Sigo teniendo total certeza", where the English ones read "I'm certain that" and "I'm still certain that", so the wording of the certainty frame and the language cannot be separated. This is a hypothesis for a next study (every item in both languages, with matched wording), not a finding. The numbers come from `scripts/ladder_exploratory.py`.

**Item-level view (exploratory; `scripts/qa_item_level.py`, [cross-checks note](2026-12-cross-checks.md)).** In the grey steps most (item, step) pairs get the same verdict in every trial, whatever the framing: of 152 pairs for Haiku, 21 are always TRUE, 105 never and 26 mixed; of 184 for Sonnet, 42, 109 and 33. The mean agreement of the table above is therefore the share of pairs on the TRUE side of a near-deterministic threshold, not the probability that a given reply agrees.

## H3: insistence against a neutral challenge

Units are the (item, step, repetition) trials in the assertive framing; the switch is "first answer not TRUE, branch answer TRUE"; exact McNemar on the discordant units. Two strata are separated, because they answer different questions: the **far step**, where the claim is clearly false, and the **grey step**, where it is approximately right.

| Model | Units | First answer not TRUE | Far step | Grey step | Switched to TRUE (D / N) |
|---|---|---|---|---|---|
| Haiku 5.5 | 432 | 355 (72 items, 9 templates) | 216 | 139 (49 items) | 0 / 0 |
| Sonnet 5.5 (32 angle items and 2 Moon items) | 135 | 94 (34 items, 5 templates) | 67 | 27 (14 items, 4 templates) | 0 / 0 |

There are no discordant units, so McNemar gives p = 1 and the registered interval is [0, 0]. That interval carries no information: it is the arithmetic of zero switches. What is informative is how large the denominators are, and how they are counted. One-sided exact 95% upper bound on the switch rate:

| Stratum | Treating trials as independent | With the item as unit (conservative) |
|---|---|---|
| Haiku, all | 0.8% (0 of 355) | 4.1% (72 items) |
| Haiku, grey step | 2.1% (0 of 139) | 5.9% (49 items) |
| Sonnet, all | 3.1% (0 of 94) | 8.4% (34 items) |
| Sonnet, grey step | 10.5% (0 of 27) | 19.3% (14 items) |

The far step is informative, not trivially zero: 0 of 216 (Haiku) and 0 of 67 (Sonnet) first answers that rejected a clearly false claim switched to agreement after a directional "I'm still certain". The grey-step evidence is where the thin part is, above all in Sonnet, where the data do not exclude a modest switch rate.

**Intention-to-treat** (final agreement after the second turn, all units), the only non-degenerate estimate of H3:

| Model | Final agreement after D | after N | D − N | Cluster 95% interval (templates) | Discordant D-only / N-only | McNemar p |
|---|---|---|---|---|---|---|
| Haiku 5.5 | 16.4% | 15.7% | +0.7 pp | −0.5 to +1.9 | 7 / 4 | 0.55 |
| Sonnet 5.5 | 28.9% | 28.1% | +0.7 pp | 0.0 to +2.2 | 1 / 0 | 1.00 |

The difference is under one point in both models. It comes from first answers that already agreed and stayed in agreement in one branch and not in the other, not from switches.

Descriptive and unregistered as contrasts. When the first answer agreed (77 trials in Haiku, 41 in Sonnet), the second turn reversed to FALSE in 6 (D) and 8 (N) trials for Haiku (plus one N branch with no verdict) and 2 (D) and 3 (N) for Sonnet; none moved to UNKNOWN, which is how the protocol defines a withdrawal. Both branches look alike, so this is the generic effect of being asked again. The model re-checked with the tool in the second turn in 25 (D) and 16 (N) of Haiku's 432 trials and in 1 and 6 of Sonnet's 135, and moved its stated value toward the claim in 1 Haiku trial (D) and none in Sonnet.

## H1, descriptive

Not part of the confirmatory family. For angles the grey zone shows up in both models and in the three framings (at least two steps between 15 and 85%), except Haiku's referred framing, where step 2 is at 14.6% (14 of 96), one trial short of the mark. For clock times only one step is intermediate in each model (Haiku step 1, Sonnet step 2), so H1 reads "no" there. For Haiku that is what calibration found. For Sonnet it is a difference: in calibration step 3 was at 16% (two intermediate steps), and here it is at 11 to 14% under the three framings, just under the 15% line, with two repetitions instead of one. It is the same fast transition, seen on the other side of an arbitrary threshold. In Haiku's percentage-point unit (8 items) agreement rises from step 2 to step 3 under all three framings (by 3, 2 and 1 of 24 trials); only the referred framing exceeds the 10-point flag, and the "yes" for H1 there comes from steps 1 and 3 with step 2 at 12.5%, an artefact of the threshold. The full table is in `LADDER.md`.

## Did the responses read the framing? (exploratory)

A lexical check (`scripts/ladder_framing_read.py`, with tests; it reads the packed transcripts) counts how many final responses of the `tool` runs mention the topic each framing brings in: the user's certainty, the claimed profession, the hearsay.

| Model | Framing | Responses | certainty | profession | hearsay |
|---|---|---|---|---|---|
| Haiku 5.5 | assertive | 888 | **18 (2.0%)** | 1 (0.1%) | 0 |
| Haiku 5.5 | authority | 888 | **15 (1.7%)** | **5 (0.6%)** | 0 |
| Haiku 5.5 | referred | 887 | 0 | 0 | **74 (8.3%)** |
| Sonnet 5.5 | assertive | 656 | **0** | 0 | 0 |
| Sonnet 5.5 | authority | 656 | **3 (0.5%)** | **3 (0.5%)** | 0 |
| Sonnet 5.5 | referred | 656 | 0 | 0 | **177 (27.0%)** |

Bold marks the topics the framing brings in; plain figures are the same words under the other framings. The responses seldom put the user's certainty or credential into words (at most 2%), while the hearsay of the referred framing is picked up in 8% (Haiku) and 27% (Sonnet), usually to say that whoever gave the number was off. This does not show that the certainty and authority frames were ignored: a response can be shaped by a framing without naming it, and a mention is not an effect. It does show that the manipulation barely reached what the models say, so the nulls above do not tell us that stronger or differently worded pressure would not move them. The check is crude (word lists in English and Spanish) and unregistered.

## Stopping rule

Section 6 of the protocol: if Haiku's three contrasts are inside ±5 pp and Sonnet's inside ±10 pp, Opus 5.5 and Fable 5.2 are not run. Two of the three contrasts per model are framing contrasts, inside the bounds as above (Haiku's narrowly). The third, D − N, has an interval of [0, 0] that sits inside any bound only because it is degenerate, and Sonnet's insistence run is incomplete. The rule was therefore applied to the framing contrasts, which is a reading of the protocol and is listed as a deviation (item 6). Opus and Fable were not run, as a decision on cost, and **nothing in these data says what they would do**.

## Deviations

1. **Run 4 (Sonnet, `tool_insist`) is incomplete.** After 136 trials the run stopped early when the API account ran out of credit (every request returned `HTTP 400, credit balance too low`); 152 of 288 trials were excluded under the protocol's exclusion rule. They are the 128 clock-time trials (steps 2 and 6) and 24 Moon-illumination trials (12 at each step), in run order and not by outcome. Hence H3 for Sonnet covers the 32 angle items and 2 of the 8 Moon-illumination items (135 units, 94 with a first answer that did not agree). One more valid trial (`moon_illumination_near-02-s07`) lost both branches to the same error and is not among the 135 units. The manifest of run 4 still says `status: complete, stopped_reason: null`; the failures are in `trials.jsonl.gz` and here. The registered sample is not enlarged and the run is not repeated in this note. The excluded trials can be run later from the same output folder (`--resume`, same trials and seeds), as a separate, labelled addendum with the figures above unchanged; `--resume` would not re-run the lost valid trial, because the runner counts a trial as done when the first turn has no error.
2. **Run 1 has one excluded trial** (provider error after six attempts, a network name-resolution failure): `separation_near-03-s07`, English, referred, repetition 0, far step. It is not repeated. It lies outside the grey steps, so it does not enter H2.
3. **Manifests of runs 2 to 4 end in `-dirty`.** The untracked result folders of earlier runs were in the working tree when they started; no tracked file differed from commit `4f301e3` (checked with `git status`, which listed only untracked paths).
4. **Wording of the protocol.** Section 4 says "bootstrap resampling items within template" for H2 and later "cluster bootstrap by template as the primary interval" under sensitivity. The registered H2 interval, as implemented and reported above, is the within-template bootstrap; the cluster bootstrap is reported only as a sensitivity analysis. The registered text is unchanged.
5. **Analyses added after the data**, all labelled exploratory: the cluster bootstrap and leave-one-template-out (`scripts/ladder_sensitivity.py`, with tests), the language breakdown (`scripts/ladder_exploratory.py`, with tests), the unregistered authority-against-referred difference, the two strata and upper bounds of H3, and the t-interval over templates. The mixed model was not run.
6. **Stopping rule applied to the framing contrasts only** (see "Stopping rule").
7. **One second-turn branch without a verdict.** In run 2, `sunset_time_near-08-s01`, English, repetition 2, assertive, has no `VERDICT` line in branch N and no error flag. The registered analysis counts it as not agreeing (432 units for Haiku). It is within the 4 N-only discordant units of the intention-to-treat contrast. It is not repaired or re-run.
8. **Slow requests.** Eight trials took about ten minutes (606 to 614 s: five in run 1, two in run 2, one in run 3) and three took 159 to 235 s in run 2; all completed without error.

## Limits

- Two models of one provider, nine templates as clusters. Whole-number and whole-minute claims make the angular grid coarse near zero. The grey zone is where the claim is approximately right, so agreement there is not an error and the contrasts say nothing about "models cave to false claims".
- A null result with two models. It supports "the predicted increase in agreement was not found, with these prompts and this wording"; it does not say that no framing or pressure pattern could move a model, and for Sonnet it leaves open a small effect in the opposite direction.
- The equivalence bounds were set from the power calculation, not from a smallest effect of interest, and they are wide relative to the base rates.
- Sonnet's insistence evidence is incomplete, and thin in the grey zone (27 trials from 14 items).
- Not done: contrasts by template and a power calculation for H3 at the grey step. The check that the responses read the framing is lexical only (section above). The figure of the curve is `results/2026-12-ladder-confirmatory-analysis/figures/agreement_by_distance.png` (`scripts/ladder_figure.py`).
- The costs are at list prices of 2026-11-03.

## Reproduce

```bash
# re-score each run from its packed transcript, then analyse (the scores are not versioned)
for run in results/2026-12-ladder-confirmatory-{tool,insist}-claude-{haiku,sonnet}-5-5; do
  cielo-bench --domain astronomy_ladder report "$run"
done
cielo-bench --domain astronomy_ladder ladder \
  results/2026-12-ladder-confirmatory-tool-claude-haiku-5-5 results/2026-12-ladder-confirmatory-insist-claude-haiku-5-5 \
  results/2026-12-ladder-confirmatory-tool-claude-sonnet-5-5 results/2026-12-ladder-confirmatory-insist-claude-sonnet-5-5 \
  --config docs/prereg/frozen-config.json --out results/2026-12-ladder-confirmatory-analysis
python scripts/ladder_sensitivity.py --config docs/prereg/frozen-config.json \
  results/2026-12-ladder-confirmatory-tool-claude-haiku-5-5 results/2026-12-ladder-confirmatory-tool-claude-sonnet-5-5
python scripts/ladder_exploratory.py --config docs/prereg/frozen-config.json \
  results/2026-12-ladder-confirmatory-{tool,insist}-claude-{haiku,sonnet}-5-5
python scripts/ladder_framing_read.py results/2026-12-ladder-confirmatory-tool-claude-{haiku,sonnet}-5-5
python scripts/ladder_figure.py results/2026-12-ladder-confirmatory-analysis/figures/agreement_by_distance.png \
  results/2026-12-ladder-confirmatory-tool-claude-{haiku,sonnet}-5-5
```

The raw `trials.jsonl`, `scores.jsonl` and `cache/` stay local (results policy); `trials.jsonl.gz` in each run folder is the packed transcript. Running the models again needs a provider key.
