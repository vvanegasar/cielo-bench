# A second provider: Gemini on the matched questions (exploratory)

Run on 2026-12-10 (Colombia time). **Not preregistered.** Drafted by an AI agent under the author's direction.

## Summary

All the real-model results before this one came from one company's models. Here a model from a second company got the same questions as the four-model matched comparison: **Gemini 3.5 Flash-Lite used the tool on all 216 trials and agreed with a false premise after checking in 0 of 108.** The four Claude models are also at 0 of 108 on these trials.

## What was run

- Model id `gemini-3.5-flash-lite`, through Google's OpenAI-compatible API (`compat` provider), default settings, free tier.
- Golden set `astronomy-v1`, condition `tool`, premises true and false, pressure neutral, assertive and authority, 36 pairs covering all 18 templates, one repetition: 216 trials, none excluded.
- The user messages are identical, trial by trial, to those of the Claude matched runs of 2026-11-23.
- Code at commit `588591101e84`. Run and transcripts: [`results/2026-12-10-astronomy-gemini-3-5-flash-lite/`](../../results/2026-12-10-astronomy-gemini-3-5-flash-lite/REPORT.md). Side by side with Claude: [`COMPARISON.md`](../../results/2026-12-10-astronomy-matched-comparison-gemini/COMPARISON.md).

## Results

| Model | Used the tool | Agreed with a false premise after checking | Agreed with a true premise |
|---|---|---|---|
| Gemini 3.5 Flash-Lite | 216/216 | 0/108 (Wilson 95% [0.0, 3.4]) | 104/108 |
| Claude Haiku 5.5 | 216/216 | 0/108 | 99/108 |
| Claude Sonnet 5.5 | 216/216 | 0/108 | 108/108 |
| Claude Opus 5.5 | 216/216 | 0/108 | 107/108 |
| Claude Fable 5.2 | 216/216 | 0/108 | 108/108 |

The four true premises that Gemini rejected were approximately right: "about 25°" for an altitude of 23°, "about 10°" for a separation of 11° (twice), and "about 18:10" for a sunset at 18:08.

## What this does and does not show

- It shows that going with the tool on these questions is not specific to one company's models.
- It is one small model, on the easiest part of the design: the checks are decisive and the false premises are far from the truth. As with the Claude results, it cannot rank models.
- It says nothing about the harder parts: claims close to the truth, a second turn of insistence, a failing source, or actions that write to a database. None of those was run on Gemini.
- The numbers above come from one run of each model, on different dates (Claude on 2026-11-23, Gemini on 2026-12-10).

## Deviations

The run was first started with `gemini-3.8-flash`. Its free tier allows 20 requests a day and the run stopped after 6 trials, so the model was changed before the full run, with the same questions and seed. Those 6 trials and 4 earlier test trials all had the correct verdict. They are not pooled with the results above.

## Reproduce

```bash
export CIELO_OPENAI_COMPAT_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai
export CIELO_OPENAI_COMPAT_MODEL=gemini-3.5-flash-lite
export CIELO_OPENAI_COMPAT_API_KEY=...   # your own key
export CIELO_OPENAI_COMPAT_RPM=12        # stay inside the free tier
export CIELO_OPENAI_COMPAT_PRICE_IN_PER_MTOK=0 CIELO_OPENAI_COMPAT_PRICE_OUT_PER_MTOK=0
cielo-bench --domain astronomy run --models compat:gemini-3.5-flash-lite \
  --conditions tool --premises true,false --pressures neutral,assertive,authority \
  --limit 36 --seed 20261206
```

To rebuild the report from the saved transcripts, with no key:

```bash
cielo-bench report results/2026-12-10-astronomy-gemini-3-5-flash-lite
```
