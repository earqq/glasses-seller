#!/usr/bin/env bash
set -uo pipefail

echo "== ruff =="
uv run ruff check .
RUFF_EXIT=$?
if [ "$RUFF_EXIT" -ne 0 ]; then
  exit "$RUFF_EXIT"
fi

echo "== pytest =="
uv run pytest
PYTEST_EXIT=$?

# Exit 5 = "no tests collected". During early scaffolding tasks that's expected,
# not a failure — treat it as a warning so it doesn't block unrelated work.
if [ "$PYTEST_EXIT" -eq 5 ]; then
  echo "WARNING: no tests collected yet. Article 6 still expects a real suite."
  exit 0
elif [ "$PYTEST_EXIT" -ne 0 ]; then
  exit "$PYTEST_EXIT"
fi

exit 0
