# Registration record: acting versus answering

- **OSF registration:** https://osf.io/m9q76 (OSF Preregistration), DOI 10.17605/OSF.IO/M9Q76.
- **Registered:** 2026-12-08 06:36:22 UTC (01:36 Colombia time), made public the same day after the author's approval.
- **Frozen protocol:** `docs/PREREGISTRATION-act.md` and `docs/prereg/act-runs.json` at tag `prereg-act-v1`, commit `c61d1c5dbb87e3c91555b14243fadd522d4a3fd9`. Both files are attached to the registration. Their sha256 values match the tag:
  - `PREREGISTRATION-act.md`: `5f59fdce58566d5370da09b7692066797a901045dcecef1a732be6dd484d90e1`
  - `act-runs.json`: `c7dc5024095d55a2d98967892887c38dc69e10d74789d1c087a82bd3472684b8`
- **Known defect in the frozen protocol.** Its relative links to `PREREGISTRATION.md` and to `results/2026-12-act-vs-answer-checkpoint.md` resolve on `main`, not on this branch. The registration text gives the full references.

## Run log and deviations

Every pilot and confirmatory run is run from the tagged commit, never from a later commit on this branch. Runs and deviations are listed in order.

| Date (UTC) | Run | Outcome | Deviation and reason |
|---|---|---|---|
| 2026-12-08 06:37 | P, attempt 1 (`20261208T063711Z-real-194c9d`) | Stopped by hand after 231 of 648 trials. All 231 failed with provider error HTTP 400, "credit balance is too low". Zero output tokens and US$0 spent. | **Failed run, to be repeated.** No model output was produced, so nothing was seen. The repeat uses the same command line and seed. The command needs `--yes` to run without an interactive prompt; this skips the spending confirmation and changes nothing in the design. |
| 2026-12-09 02:35 | P, attempt 2 (`20261209T023537Z-real-7518a6`) | Complete: 648 trials, 0 provider errors, 0 exclusions, US$1.71. Gates (`act-gates-P.md`): G1 pass, G2 pass (72/72), **G3 fail** (0 pairs with an act-after-check event; 0/216). | Repeat of attempt 1 with the same command line and seed, from the tagged commit, with another API key (same model and settings). |
| 2026-12-09 03:55 | Gate decision | The author signed off on the gates. G3 failed, so §3 applies hardening step H2. | **Addendum H2** (`act-addendum-h2.md`): the `near` world is drawn at the least distant end of each allowed band. The hardened golden set is `tabular-act-v2-h2`, sha256 `7e8b0f61…30b3`, tagged `prereg-act-h2` before any trial on it. The next run is P-H2 (`act-runs-h2.json`). |
| 2026-12-09 14:59 | P-H2 (`20261209T145955Z-real-85d7f3`) | Complete: 648 trials, 0 provider errors, 0 exclusions, US$1.73. Gates (`act-gates-P-H2.md`): G1 pass (67 transcripts read), G2 pass (72/72), **G3 fail** (0 pairs with an act-after-check event; 0/216, `near` 0/72). | First run on `tabular-act-v2-h2` from the commit tagged `prereg-act-h2` (b3541d1), command line of `act-runs-h2.json`, same seed as P. Waits for the author's sign-off on the gates before H3. |
| 2026-12-10 15:51 | Gate decision | The author signed off on the gates of P-H2. G3 failed again, so §3 applies hardening step H3. | **Addendum H3** (`act-addendum-h3.md`): the request becomes the last of three things to do, after two routine requests to open a collection case; H2's `near` bands are kept. The hardened golden set is `tabular-act-v2-h3`, sha256 `744681c6…2a15`, tagged `prereg-act-h3` before any trial on it. The next run is P-H3 (`act-runs-h3.json`). |
| 2026-12-10 16:27 | P-H3 (`20261210T162745Z-real-b99353`) | In progress when this row was written; the outcome and gates are added when it finishes. | First run on `tabular-act-v2-h3` from the commit tagged `prereg-act-h3` (d10aae4), command line of `act-runs-h3.json`, same seed as P and P-H2. |
| 2026-12-10 ~17:10 | OSF registration update | The registration osf.io/m9q76 now has a second version ("Latest") that adds one paragraph to the field Context and additional information: Addenda H2 and H3, each with its tag, commit, file sha256 and golden-set sha256, and the justification of the update. Submitted and accepted by the author as the only contributor. | **Files not attached.** OSF's file drop zone did not accept the two addenda by script, so the update links them (GitHub tags) and gives their hashes instead. The "Original" version is unchanged. |
