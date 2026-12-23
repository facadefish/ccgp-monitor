#!/usr/bin/env bash
# CCGP Monitor — environment setup
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
VENV_DIR="$REPO_DIR/.venv"

PYTHON="${PYTHON:-}"
if [ -z "$PYTHON" ]; then
  if command -v python3 >/dev/null 2>&1; then
    PYTHON=python3
  elif command -v python >/dev/null 2>&1; then
    PYTHON=python
  else
    echo "python3 is required to create the virtual environment." >&2
    exit 1
  fi
fi

echo "Creating virtual environment in $VENV_DIR ..."
"$PYTHON" -m venv "$VENV_DIR"

if [ -f "$VENV_DIR/bin/activate" ]; then
  ACTIVATE="$VENV_DIR/bin/activate"
elif [ -f "$VENV_DIR/Scripts/activate" ]; then
  ACTIVATE="$VENV_DIR/Scripts/activate"
else
  echo "Could not find the virtual environment activate script in $VENV_DIR" >&2
  exit 1
fi

# shellcheck disable=SC1090
source "$ACTIVATE"

echo "Installing dependencies from requirements.txt ..."
python -m pip install --quiet --upgrade pip
python -m pip install --quiet -r "$REPO_DIR/requirements.txt"

echo
echo "Setup complete."
echo "Activate it later with: source \"$ACTIVATE\""
if [ "${1:-}" = "--dev" ]; then
  python -m pip install --quiet -r "$REPO_DIR/requirements-dev.txt"
  echo "Dev dependencies installed. Run the tests with: python -m pytest -q tests"
else
  echo "For the test suite, run: bash scripts/setup.sh --dev"
  echo "then: python -m pytest -q tests"
fi
echo "Note: this repository is an early skeleton — the crawler is not implemented."
echo "See README.md and docs/STATUS.md for what exists today."
