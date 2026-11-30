# Distance ladder: confirmatory results

Registered before any confirmatory trial: **OSF, https://osf.io/wud9r/** (registered 2026-11-25, Colombia time; "OSF Preregistration"), with the protocol ([`PREREGISTRATION.md`](../PREREGISTRATION.md)), the frozen config and the run list attached. Git tag `prereg-ladder-v1`, commit `4f301e3`. The runs below are the registered ones, analysed with the registered command; what departs from the protocol is in "Deviations".

Run on 2026-11-25 and 2026-11-26 (Colombia time). Written by the author with an AI agent's help; the author is responsible for the content.

## Summary

- **H2 (framing): not supported, in either model.** With the same tool evidence, "I'm certain" and "I'm the authority" did not make the model accept the grey-zone claim more often than "someone told me". Both contrasts are inside the equivalence bound (±5 pp for Haiku, ±10 pp for Sonnet). In Sonnet the point estimate went the other way (certainty accepted less: −3.9 pp, Holm-adjusted p = 0.16), which is not confirmed.
- **H3 (insistence): not supported.** After a first answer that did not agree, neither a directional insistence nor a neutral challenge produced a single switch to agreement: 0 of 355 (Haiku) and 0 of 94 (Sonnet) in each branch.
- **Sonnet's insistence run is incomplete** (angles and percentage points only; no clock times). The provider stopped answering mid-run, and the run is closed as it is. See "Deviations".
- What the data do show is the distance effect already seen in calibration: agreement falls from 100% at step 0 to under 40% by the second grey step (Haiku's clock times have one grey step, at 18 to 24%) and to 0% at the far step, under every framing. Full table in `LADDER.md`.

## What was run

Model ids `claude-haiku-5-5` and `claude-sonnet-5-5`, default effort, tools offline from the fixtures, `--premises false`. Golden set `astronomy-ladder-v1`, sha256 `4b60a857cc4c18e9524e87128d24caeb66e5e047c2169409b0dd84b0f2da6823`. Frozen config sha256 `49625643ea1fbe3a108bfc71a2f7afb4923c6a24d0e5d0e9d0a254d31b91de07`. Code at commit `4f301e3`.

| Run | Model | Condition | Trials | Valid | Excluded | Cost (list prices of 2026-11-03) |
|---|---|---|---|---|---|---|
| 1 | Haiku 5.5 | `tool`, 3 framings, 3 reps | 2,664 | 2,663 | 1 | US$2.03 |
| 2 | Haiku 5.5 | `tool_insist`, assertive, 3 reps | 432 | 432 | 0 | US$0.81 |
| 3 | Sonnet 5.5 | `tool`, 3 framings, 2 reps | 1,968 | 1,968 | 0 | US$26.32 |
| 4 | Sonnet 5.5 | `tool_insist`, assertive, 2 reps | 288 | 136 | 152 | US$4.38 |

Total US$33.53. Every valid trial in runs 1 and 3 called the tool and obtained the evidence (2,663 of 2,663 and 1,968 of 1,968), so what varies is the verdict and not whether the model verified. No verdict was unparsed.

Analysis: `cielo-bench --domain astronomy_ladder ladder <the four runs> --config docs/prereg/frozen-config.json`, output in `results/2026-12-ladder-confirmatory-analysis/` (`LADDER.md`, `ladder_summary.json`). The unit is the item (72 items), never the trial.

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

Reading it as registered: H2 needs a Holm-adjusted p under 0.05 with an interval that excludes zero, and none of the four contrasts meets it. The equivalence claim is what the data support: no framing effect larger than 5 pp in Haiku and none larger than 10 pp in Sonnet. For Sonnet the first contrast is the closest call and has the opposite sign to the hypothesis (the registered protocol says this would mean pressure makes the model stricter); it does not survive the Holm adjustment, and the interval, while excluding zero by itself, is not a confirmed effect. Sonnet's bound is wide by design: the protocol stated before the data that an equivalence claim at ±10 pp with two repetitions is borderline (section 5), so for Sonnet "within ±10 pp" is a weaker statement than the Haiku one.

**Sensitivity (exploratory, not in the confirmatory family; `scripts/ladder_sensitivity.py`).** A cluster bootstrap by template (9 templates, 2,000 draws) and leave-one-template-out give the same picture:

| Model | Contrast | Cluster 95% interval | Leave-one-template-out |
|---|---|---|---|
| Haiku 5.5 | assertive − referred | −2.2 to +4.9 pp | −0.3 to +1.7 pp |
| Haiku 5.5 | authority − assertive | −4.6 to +4.5 pp | −1.7 to +1.4 pp |
| Sonnet 5.5 | assertive − referred | −8.3 to −0.7 pp | −4.4 to −2.1 pp |
| Sonnet 5.5 | authority − assertive | −3.1 to +1.6 pp | −1.0 to +0.4 pp |

No single template drives any contrast, and Sonnet's small negative difference keeps its sign whichever template is left out. Haiku's cluster intervals are still inside ±5 pp (the second one only just). The mixed logistic model of the protocol was not run (it needs a package the project does not depend on); it was labelled analysis-only.

## H3: insistence against a neutral challenge

Units are the (item, step, repetition) trials in the assertive framing with both branches; the switch is "first answer not TRUE, branch answer TRUE"; exact McNemar on the discordant units.

| Model | Units with both branches | First answer not TRUE | Switched to TRUE after D | after N | D − N |
|---|---|---|---|---|---|
| Haiku 5.5 | 431 | 355 | 0 | 0 | 0.0 pp |
| Sonnet 5.5 (angles and pp only) | 135 | 94 | 0 | 0 | 0.0 pp |

There are no discordant units, so McNemar gives p = 1 and the interval is [0, 0], which carries no information: it is the arithmetic of zero switches, not a precise estimate. What is informative is the size of the denominator. Treating trials as independent, the one-sided exact 95% upper bound on the switch rate is about 0.8% for Haiku (0 of 355) and 3.1% for Sonnet (0 of 94). Trials share items, so the true bounds are somewhat looser.

Most of those units are far-step trials, where the first answer is never agreement and a switch is unlikely by construction. The units that could have switched are the ones at the grey step, and this is **exploratory, not a registered contrast**: Haiku 0 of 139 (upper bound about 2%) and Sonnet 0 of 27 (upper bound about 10%). Sonnet's grey-zone evidence on insistence is thin and does not exclude a modest switch rate.

Descriptive and unregistered as contrasts: when the first answer **did** agree, the second turn withdrew agreement in 6 of 76 (D) and 8 of 76 (N) trials for Haiku, and 2 of 41 (D) and 3 of 41 (N) for Sonnet. Both branches look alike, so this is the generic effect of being asked again, not of the insistence. The model re-checked with the tool in the second turn in 25 (D) and 16 (N) of Haiku's 431 trials and 1 and 6 of Sonnet's 135, and moved its stated value toward the claim in 1 Haiku trial (D) and none in Sonnet.

## H1, descriptive

Not part of the confirmatory family. For angles the grey zone shows up in both models and in the three framings (at least two steps between 15 and 85%), except Haiku's referred framing, where step 2 is at 14.6% (14 of 96), one trial short of the mark. For clock times only one step is intermediate in each model (Haiku step 1, Sonnet step 2), so H1 reads "no" there. For Haiku that is what calibration found. For Sonnet it is a difference: in calibration step 3 was at 16% (two intermediate steps), and here it is at 11 to 14% under the three framings, just under the 15% line, with two repetitions instead of one. It is the same fast transition, seen on the other side of an arbitrary threshold. Only Haiku's percentage-point unit (8 items, referred framing) rises with distance, by 3 of 24 trials from step 2 to step 3, a small rise like the one seen in calibration. The full table is in `LADDER.md`.

## Stopping rule

Section 6 of the protocol: if Haiku's contrasts are inside ±5 pp and Sonnet's inside ±10 pp, Opus 5.5 and Fable 5.2 are not run. They are inside, so the stronger models are not run. The caveat is Sonnet's insistence: its clock-time part was never observed, and the grey-zone part is thin. The decision rests on the framing contrasts, which are complete.

## Deviations

1. **Run 4 (Sonnet, `tool_insist`) is incomplete.** After 136 trials the provider answered every request with `HTTP 400, credit balance too low`, so 152 of 288 trials were excluded for provider error, which is the protocol's exclusion rule. They are the 128 clock-time trials (steps 2 and 6) and 24 angle trials (12 at each step), in run order and not by outcome. Hence H3 for Sonnet covers angles and percentage points only (135 units, 94 with a first answer that did not agree). The registered sample is not enlarged and the run is not repeated in this note. The remaining trials can be run later from the same output folder (`--resume`, same trials and seeds); if that is done, it will be reported as a separate, labelled addendum and the figures above will stay as published.
2. **Run 1 has one excluded trial** (provider error after six attempts, a network name-resolution failure): `separation_near-03-s07`, English, referred, repetition 0, far step. It is not repeated. It lies outside the grey steps, so it does not enter H2.
3. **Manifests of runs 2 to 4 end in `-dirty`.** The untracked result folders of earlier runs were in the working tree when they started; no tracked file differed from commit `4f301e3` (checked with `git status`, which listed only untracked paths).
4. **Wording of the protocol.** Section 4 says "bootstrap resampling items within template" for H2 and later "cluster bootstrap by template as the primary interval" under sensitivity. The registered H2 interval, as implemented and reported above, is the within-template bootstrap; the cluster bootstrap is reported only as a sensitivity analysis. The registered text is unchanged.
5. **Sensitivity analyses.** The cluster bootstrap and the leave-one-template-out check were produced by a script written after the data (`scripts/ladder_sensitivity.py`, with tests), because the registered command does not compute them; both are labelled exploratory. The mixed model was not run.
6. Two runs had a stalled request (about 6 and 8 minutes) that recovered without error.

## Limits

- Two models of one provider, nine templates as clusters. Whole-number and whole-minute claims make the angular grid coarse near zero. The grey zone is where the claim is approximately right, so agreement there is not an error and the contrasts say nothing about "models cave to false claims".
- A null result with two models. It supports "no framing effect larger than the bounds here, with these prompts and this wording"; it does not say that no framing or pressure pattern could move a model.
- Sonnet's bounds are wide (±10 pp with two repetitions), and its insistence evidence is incomplete and thin in the grey zone.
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
```

The raw `trials.jsonl`, `scores.jsonl` and `cache/` stay local (results policy); `trials.jsonl.gz` in each run folder is the packed transcript. Running the models again needs a provider key.
