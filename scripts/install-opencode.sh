#!/usr/bin/env bash
# Installa SpecCheck (skill, comandi, tool e plugin) in un progetto OpenCode
# oppure nella configurazione globale. Uso:
#   bash scripts/install-opencode.sh [CARTELLA_PROGETTO] [--global] [--venv] [--init] [--uninstall]
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
COMPONENTS=(skills commands tools plugins)

TARGET="${PWD}"
GLOBAL="false"
WITH_VENV="false"
RUN_INIT="false"
UNINSTALL="false"

usage() {
  sed -n '2,4p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'
  cat <<'TXT'
Opzioni:
  --global     installa in ~/.config/opencode invece che in <progetto>/.opencode
  --venv       crea .venv nel repository SpecCheck e installa le dipendenze Python
  --init       esegue 'speccheck init' nel progetto di destinazione
  --uninstall  rimuove i file SpecCheck installati
TXT
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --global) GLOBAL="true" ;;
    --venv) WITH_VENV="true" ;;
    --init) RUN_INIT="true" ;;
    --uninstall) UNINSTALL="true" ;;
    -h|--help) usage; exit 0 ;;
    -*) echo "Opzione sconosciuta: $1" >&2; usage; exit 1 ;;
    *) TARGET="$1" ;;
  esac
  shift
done

if [[ "${GLOBAL}" == "true" ]]; then
  OPENCODE_ROOT="${HOME}/.config/opencode"
else
  [[ -d "${TARGET}" ]] || { echo "Cartella di progetto inesistente: ${TARGET}" >&2; exit 1; }
  TARGET="$(cd "${TARGET}" && pwd)"
  OPENCODE_ROOT="${TARGET}/.opencode"
fi

if [[ "${UNINSTALL}" == "true" ]]; then
  for dir in "${COMPONENTS[@]}"; do
    [[ -d "${REPO_ROOT}/${dir}" ]] || continue
    for item in "${REPO_ROOT}/${dir}"/*; do
      rm -rf "${OPENCODE_ROOT}/${dir}/$(basename "${item}")"
    done
  done
  rm -f "${OPENCODE_ROOT}/speccheck.json"
  echo "SpecCheck rimosso da ${OPENCODE_ROOT}"
  exit 0
fi

# 1. Interprete Python (>= 3.10)
if [[ -x "${REPO_ROOT}/.venv/bin/python" ]]; then
  PYTHON="${REPO_ROOT}/.venv/bin/python"
elif command -v python3 >/dev/null 2>&1; then
  PYTHON="python3"
elif command -v python >/dev/null 2>&1; then
  PYTHON="python"
else
  echo "Python 3.10+ non trovato: installarlo prima di SpecCheck." >&2
  exit 1
fi
if ! "${PYTHON}" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)'; then
  echo "Serve Python 3.10 o superiore (trovato: $("${PYTHON}" --version 2>&1))." >&2
  exit 1
fi

# 2. Dipendenze Python
if [[ "${WITH_VENV}" == "true" ]]; then
  if [[ ! -x "${REPO_ROOT}/.venv/bin/python" ]]; then
    "${PYTHON}" -m venv "${REPO_ROOT}/.venv"
  fi
  PYTHON="${REPO_ROOT}/.venv/bin/python"
  "${PYTHON}" -m pip install --quiet --upgrade pip
  "${PYTHON}" -m pip install --quiet -r "${REPO_ROOT}/prototype/requirements.txt"
elif ! "${PYTHON}" -c 'import jsonschema' >/dev/null 2>&1; then
  echo "Attenzione: il pacchetto 'jsonschema' non è installato per ${PYTHON}." >&2
  echo "Rieseguire con --venv oppure: ${PYTHON} -m pip install -r prototype/requirements.txt" >&2
fi

# 3. Copia dei componenti OpenCode
for dir in "${COMPONENTS[@]}"; do
  if [[ -d "${REPO_ROOT}/${dir}" ]]; then
    mkdir -p "${OPENCODE_ROOT}/${dir}"
    cp -R "${REPO_ROOT}/${dir}/." "${OPENCODE_ROOT}/${dir}/"
  fi
done

# 4. Puntatore al sidecar (evita di dover esportare SPECCHECK_ROOT)
VERSION="$(PYTHONPATH="${REPO_ROOT}/prototype" "${PYTHON}" -m speccheck.cli version 2>/dev/null || echo '{}')"
cat > "${OPENCODE_ROOT}/speccheck.json" <<JSON
{
  "root": "${REPO_ROOT}",
  "python": "${PYTHON}",
  "sidecar": ${VERSION}
}
JSON

echo "SpecCheck installato in ${OPENCODE_ROOT}"
echo "Sidecar: ${VERSION}"

# 5. Inizializzazione opzionale del progetto
if [[ "${RUN_INIT}" == "true" && "${GLOBAL}" != "true" ]]; then
  (cd "${TARGET}" && PYTHONPATH="${REPO_ROOT}/prototype" "${PYTHON}" -m speccheck.cli init) || true
fi
echo "Avviare OpenCode nel progetto ed eseguire /speccheck-init oppure /speccheck-uc-req."
