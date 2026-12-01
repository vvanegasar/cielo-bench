# This run is incomplete

`manifest.json` says `status: complete` and `stopped_reason: null`, but 152 of the 288 trials failed with
`HTTP 400: credit balance too low` after the 136th trial and are excluded for provider error (the protocol's
exclusion rule). The failures are in `trials.jsonl.gz`. They are all the 128 clock-time trials and 24 Moon-illumination
trials; one more valid trial lost both branches to the same error.

The registered sample was not enlarged and the run was not repeated. The excluded trials can be run later from this
folder with `--resume` (same trials and seeds) as a separate, labelled addendum.

Details: `docs/results/2026-12-ladder-confirmatory.md`, "Deviations", item 1. The manifest is left as the run wrote it.
