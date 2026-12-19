# Open-models study: registration record

- **Registration:** [osf.io/489ua](https://osf.io/489ua) (OSF Preregistration), public. Registered 2026-12-16 14:40:10 UTC, before any trial was run.
- **Registered files:** [`docs/PREREGISTRATION-open-models.md`](../PREREGISTRATION-open-models.md) (sha256 `10ce8a51f224881816632daba4e2747eeef2d6895ae54803ba1696bccfc7abcb`) and [`open-models-runs.json`](open-models-runs.json) (sha256 `09df94c6459c958624fb8992e701bae2549f0c702c1ffccd08606c45af07c892`). Both are unchanged in this repository.
- **Code:** commit `a08500c24083`, tag `prereg-open-v1`. Both runs report this commit, with no `-dirty` suffix.

## Runs

| Run | Model | Run id | Started (UTC) | Finished (UTC) | Trials |
|---|---|---|---|---|---|
| OM-L | `ollama:llama3.1:8b` | `20261216T144307Z-real-46652a` | 2026-12-16 14:43 | 2026-12-16 16:55 | 432 |
| OM-Q | `ollama:qwen3:8b` | `20261216T165519Z-real-15d11f` | 2026-12-16 16:55 | 2026-12-19 00:55 | 432 |

The commands are the ones in `open-models-runs.json`. One flag was added: `--out`, which only sets the output folder. It put each run outside the working tree so the recorded commit stayed clean. Both runs used Ollama 0.40.22 on localhost with `OLLAMA_FLASH_ATTENTION=1` and `OLLAMA_KV_CACHE_TYPE=q8_0`.

**OM-Q was interrupted once.** At 279 of 432 trials (2026-12-16 23:23 UTC), the scheduler paused the run because the laptop's battery was low.
- The run resumed on 2026-12-18 at 22:04 UTC with `--resume`, under the same commit, settings and run id. It finished all 432 trials with no provider errors.
- Earlier automatic restarts, on 17–18 December, exited before completing any trial. The cause was a local scheduler setting; no benchmark code was involved.

## Analysis script

The registered tests (§1, §4 and §5) are implemented in [`scripts/open_models_analysis.py`](../../scripts/open_models_analysis.py), sha256 `f4657ef0cea98e152919404cd049514a53a2826a0b7d0cfc87725365ced90e23`.

- **Frozen** on 2026-12-16 at 23:28:50 UTC. OM-L had finished; no result of either run had been opened.
- **Published** the same night, before any result was opened, as commit `e864300541058a10c6d29f5b594f48b10f0999fd` on branch `open-models-analysis`. The file here is the same blob.
- **Tested** before the freeze only on simulated runs with the same design (`sim:agreeable` and `sim:careful`).
- **Interim look:** on 2026-12-16, after the freeze, the frozen script was run once on OM-L alone, while OM-Q was still running. OM-Q's results were not opened until it finished. The interim look changed nothing: not the script, the runs or the stop date.

## What the author knew before the human check (§4)

From the interim look, the author knew before the blind check:
- Llama's aggregate count (4 of 64);
- that all four counted trials used the neutral framing;
- the content of two of them (the Moon below the horizon; a sunset at 18:08).

The author did not know which items in the shuffled packets the scorer counted. The registered check runs as planned, and this knowledge is reported with its results.
