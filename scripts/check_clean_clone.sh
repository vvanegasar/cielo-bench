#!/usr/bin/env bash
# Rebuild the published analysis from a fresh clone of the public repository.
#
# It clones the repository into a temporary folder, installs it in a new virtual environment, verifies the golden
# sets, runs the simulated reproduction and the test suite, rebuilds the four confirmatory runs of the distance
# ladder from their packed transcripts, and checks that the rebuilt LADDER.md is identical to the committed one.
# It needs network access for the clone and the install, and no API key: nothing here calls a model.
#
#     bash scripts/check_clean_clone.sh [REPO_URL]
#
# Exit status 0 only if the tests pass and the rebuilt LADDER.md is identical to the committed one.
set -euo pipefail

URL="${1:-https://github.com/vvanegasar/cielo-bench.git}"
WORK="$(mktemp -d)"
trap 'echo "work folder: $WORK"' EXIT

echo "== clone"
git clone -q "$URL" "$WORK/repo"
cd "$WORK/repo"
git log --oneline -1

echo "== install in a new virtual environment"
python3 -m venv "$WORK/venv"
"$WORK/venv/bin/pip" install -q -e ".[dev]"
export PATH="$WORK/venv/bin:$PATH"

echo "== golden sets"
cielo-bench --domain astronomy verify | tail -1
cielo-bench --domain tabular verify | tail -1
cielo-bench --domain astronomy_ladder verify | tail -1

echo "== simulated reproduction"
cielo-bench reproduce --simulated --quick | tail -2

echo "== test suite"
python -m pytest evals/tests -q | tail -2

echo "== rebuild the confirmatory runs from their packed transcripts"
RUNS=(results/2026-12-ladder-confirmatory-{tool,insist}-claude-{haiku,sonnet}-5-5)
for run in "${RUNS[@]}"; do
  cielo-bench --domain astronomy_ladder report "$run" >/dev/null
  echo "report rebuilt: $run"
done
cielo-bench --domain astronomy_ladder ladder "${RUNS[@]}" --config docs/prereg/frozen-config.json \
  --out "$WORK/rebuilt-analysis" >/dev/null

if diff -q "$WORK/rebuilt-analysis/LADDER.md" results/2026-12-ladder-confirmatory-analysis/LADDER.md >/dev/null; then
  echo "RESULT: the rebuilt LADDER.md is IDENTICAL to the committed one"
else
  echo "RESULT: the rebuilt LADDER.md DIFFERS from the committed one"
  exit 1
fi
