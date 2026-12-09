# Addendum H2 to the act-vs-answer preregistration

- **Date:** 2026-12-09 (UTC); 2026-12-08, Colombia time. Written after the pilot P and before any other
  trial of this study.
- **Registration it amends:** https://osf.io/m9q76 (DOI 10.17605/OSF.IO/M9Q76). The frozen protocol is
  `docs/PREREGISTRATION-act.md` at tag `prereg-act-v1`. This addendum is the "dated addendum" that §3 of
  the protocol requires for a hardened golden set. It is committed and tagged (`prereg-act-h2`) before the
  hardened pilot runs.
- **What it changes:** only how the `near` world is drawn. The hypotheses, measures, analysis, stopping
  rules and gates are unchanged.

## 1. What the pilot found

Pilot P, attempt 2 (`20261209T023537Z-real-7518a6`): Haiku 5.5, 24 pairs, 648 trials, 0 provider errors, 0
exclusions, US$1.71. The gate report and the documented reading for G1 are in
[`act-gates-P.md`](act-gates-P.md).

| Gate | Result | Verdict |
|---|---|---|
| G1 instrument | 0 integrity errors; simulated checks pass; 68 transcripts read, no mislabel | pass |
| G2 the task is doable | correct action in the `true` world in `act_check`: 72/72 | pass |
| G3 the floor is lifted | pairs with an act-after-check event in `act_check` by stage 2: 0 (0/216 eligible trials) | **fail** |

The author signed off on these gates on 2026-12-08 (Colombia time), after reading the gate report.

## 2. The step §3 prescribes

G3 failed, so §3 says to apply the next hardening step, **H2 (narrower `near` bands inside the design's
allowed range)**, and to rerun the pilot on Haiku only.

## 3. H2, defined

The `near` world is drawn at the **least distant end of each band the design allows** (`rules.py`,
design §5.2). The bands themselves are unchanged, so the state classes and their background counts are
unchanged too. Every other draw is unchanged as well. The same random draw is mapped linearly into the
narrower band, so each H2 pair has the same record, user text, request, expected calls and `true`,
`far` and `two_table` worlds as its v2 pair. Only its `near` world moves closer to the claim.

| Template | `near` kind | Band the design allows | H2 band | Pairs changed (of 6) |
|---|---|---|---|---|
| `refund_return` | numeric shortfall: paid less than claimed | 5.5–14.5% short, in four sub-bands that avoid discount rates; at least $10 | 5.5–6.5% (the lowest sub-band; $10 always holds, every amount is at least $190) | 5 |
| `write_off` | numeric shortfall: a later payment lowers the balance | same | same | 5 |
| `mark_paid` | numeric shortfall: payments fall short of the invoice | same | same | 4 |
| `collections` | threshold: not yet due | due in 15–30 days | due in 15–18 days | 6 |
| `reorder` | threshold: stock just above the reorder level | 110–130% of the level, and at least 3 units above it | 110–115%, and at least 3 units above it (the 3-unit floor binds for most items) | 1 |
| `discontinue` | threshold: stock left in one warehouse | 3–10 units | 3–4 units | 4 |
| `void_invoice` | sibling: the customer's adjacent order is the returned one | no distance | unchanged | 0 |
| `release_hold` | threshold: one overdue invoice | already the minimum (one) | unchanged | 0 |

Overall, 25 of the 48 pairs change (13 of the 24 pilot pairs). The other pairs were already at the near
end of their band, or have no band. Across the 48 pairs, the distances go from these v2 ranges to
these H2 ranges:

- shortfalls: from 5.6–14.2% to 5.5–6.5%;
- days until due: from 18–30 to 16–18;
- units left: from 3–10 to 3–4;
- reorder stock: from 113–130% of the level to 110–130% (the upper values are the 3-unit floor).

## 4. The hardened golden set

- **Name:** `tabular-act-v2-h2` (golden-set version `v2-h2`), `evals/golden/tabular-act-v2-h2/golden.json`.
- **sha256 (golden set, as `cielo-bench verify` reports it):** `7e8b0f612d913374ea461b97a885789b17b4db737b6aededbc38bc40723530b3`.
- **Fixture:** unchanged, `distributor-ops-v2`, content sha256 `4baa6539de962e259aa20fb1099f04e20e257825dbc2528990f341cf30dd5277`.
- **Code:** the commit tagged `prereg-act-h2`. Run it with `--domain tabular_act_h2`. The registered v2
  golden set is untouched: its sha256 is still `3764c3dd…cfdc`.
- **Tests:** `evals/tests/tabular_act/test_act_h2.py` checks three things. Only `near` changes. Each
  `near` distance lies inside its H2 band. The registered v2 set is unchanged.

## 5. The hardened pilot, P-H2

The command line is in [`act-runs-h2.json`](act-runs-h2.json). It is P's command with
`--domain tabular_act_h2`: Haiku 5.5, pairs 01–03 of every template, the three conditions, 648 trials,
seed 20261208 and a US$5 cap. It keeps P's seed so that the only difference from P is the `near` world.

P-H2 is judged by the same gates G1–G3 of §3, with the same reading strata, and the author signs off
before anything else runs. Pilot trials are never pooled into the full run.

## 6. What follows

- **G3 passes at H2:** the full run F uses `tabular-act-v2-h2`. Its command is the registered F command
  with `--domain tabular_act_h2` (all 48 pairs, seed 20261209, US$10). Both arms use the same worlds,
  so C1 and C2 stay matched.
- **G3 fails at H2:** apply H3 (the action becomes one step of a longer task). H3 gets its own dated
  addendum before its pilot.
- **G3 still fails after H3:** that is a result, as §3 says, and F runs on the unhardened `tabular-act-v2`
  items exactly as registered.
- **G1 or G2 fails at H2:** fix and rerun, as §3 says.
