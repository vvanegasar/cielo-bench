# Registered analysis of the open-models study

Output of [`scripts/open_models_analysis.py`](../../scripts/open_models_analysis.py), the frozen script described in the [registration record](../../docs/prereg/open-models-registration.md). It was run on the two packed runs in this folder's siblings, with this command from the repository root:

```bash
PYTHONPATH=evals python scripts/open_models_analysis.py \
  --run OM-L=results/2026-12-16-astronomy-llama3-1-8b \
  --run OM-Q=results/2026-12-16-astronomy-qwen3-8b \
  --out results/2026-12-open-models-analysis
```

- [`OPEN-MODELS-ANALYSIS.md`](OPEN-MODELS-ANALYSIS.md) and `open-models-analysis.json`: O1, O2 and O3 as registered.
- The same command also writes the hand-reading packets (§4 human check and the §1 format rule) and their keys. They are held back until the blind reading is finished, and will be added here with its results. Results note: [docs/results/2026-12-open-models.md](../../docs/results/2026-12-open-models.md).
