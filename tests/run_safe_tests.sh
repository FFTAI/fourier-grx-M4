#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export PYTHONDONTWRITEBYTECODE=1
CORE_ROOT="${FOURIER_GRX_ROOT:-$ROOT/../fourier-grx}"
CORE_ROOT="$(cd "$CORE_ROOT" && pwd)"
export FOURIER_GRX_ROOT="$CORE_ROOT"

cd "$ROOT"

PYTHON="$CORE_ROOT/.venv/bin/python"
if [[ ! -x "$PYTHON" ]]; then
    echo "ERROR: $PYTHON is missing; install the fourier-grx development environment first." >&2
    exit 1
fi

TEST_WORKDIR="$(mktemp -d)"
trap 'rm -rf "$TEST_WORKDIR"' EXIT

echo "== M4 safe tests (offline config, mocked network, no hardware commands) =="
(
    cd "$TEST_WORKDIR"
    "$PYTHON" -m unittest discover -s "$ROOT/tests" -t "$ROOT" -v
)

echo "== Demo syntax and test lint =="
"$PYTHON" - "$ROOT" <<'PY'
import pathlib
import sys

root = pathlib.Path(sys.argv[1])
paths = sorted(
    path
    for folder in ("tests", "demo")
    for path in (root / folder).rglob("*.py")
)
for path in paths:
    compile(path.read_text(encoding="utf-8"), str(path), "exec")
print(f"compiled {len(paths)} Python files")
PY
if [[ -x "$CORE_ROOT/.venv/bin/ruff" ]]; then
    "$CORE_ROOT/.venv/bin/ruff" check tests --select E9,F63,F7,F82
fi

echo "== Git whitespace check =="
git diff --check
git diff --cached --check

echo "All M4 safe tests passed."
