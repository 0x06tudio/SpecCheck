#!/usr/bin/env bash
# Esegue il sidecar SpecCheck mantenendo la cartella corrente (il progetto analizzato).
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
PROTOTYPE_DIR="${REPO_ROOT}/prototype"

if [[ -x "${REPO_ROOT}/.venv/bin/python" ]]; then
  PYTHON="${REPO_ROOT}/.venv/bin/python"
elif [[ ( "${OSTYPE:-}" == msys* || "${OSTYPE:-}" == cygwin* ) && -x "${REPO_ROOT}/.venv/Scripts/python.exe" ]]; then
  PYTHON="${REPO_ROOT}/.venv/Scripts/python.exe"
else
  PYTHON="python3"
fi

export PYTHONPATH="${PROTOTYPE_DIR}${PYTHONPATH:+:${PYTHONPATH}}"
export PYTHONIOENCODING="utf-8"
exec "${PYTHON}" -m speccheck.cli "$@"
