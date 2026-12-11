#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

TARGET="${PWD}"
GLOBAL="false"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --global)
      GLOBAL="true"
      shift
      ;;
    *)
      TARGET="$1"
      shift
      ;;
  esac
done

if [[ "${GLOBAL}" == "true" ]]; then
  OPENCODE_ROOT="${HOME}/.config/opencode"
else
  OPENCODE_ROOT="${TARGET}/.opencode"
fi

for dir in skills commands tools plugins; do
  if [[ -d "${REPO_ROOT}/${dir}" ]]; then
    mkdir -p "${OPENCODE_ROOT}/${dir}"
    cp -R "${REPO_ROOT}/${dir}/." "${OPENCODE_ROOT}/${dir}/"
  fi
done

echo "SpecCheck installato in ${OPENCODE_ROOT}"
echo "Esporta SPECCHECK_ROOT=${REPO_ROOT} se esegui OpenCode da un repository esterno."
