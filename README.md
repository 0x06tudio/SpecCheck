<div align="center">
  <img src="assets/SpecCheck_Logo.png" alt="SpecCheck Logo" width="220" />
  <h1>SpecCheck</h1>
  <p>
    <strong>Verifica automatizzata della tracciabilità end-to-end da Casi d'Uso a Requisiti e Codice Sorgente per OpenCode</strong>
  </p>
  <p>
    <em>Progetto di Ingegneria del Software (A.A. 2026/2027) — Università degli Studi di Padova</em><br />
    <em>Capitolato C9 proposto da Zucchetti S.p.A.</em>
  </p>
</div>

---

## Panoramica

**SpecCheck** estende l'agente **OpenCode** con un controllo della
tracciabilità: non genera codice, verifica che

1. ogni **caso d'uso** trovi corrispondenza nelle **specifiche dei requisiti**;
2. il **codice sorgente** implementi i **requisiti** (fase MVP).

> **Stato: Proof of Concept (RTB).** Acquisizione dei casi d'uso (Mermaid,
> PlantUML, XMI, schede Markdown), confronto deterministico e semantico casi
> d'uso → requisiti, report a terminale e HTML, installazione unificata in
> OpenCode. Il confronto requisiti → codice è previsto per l'MVP.
> Dettaglio in [`docs/stato_poc.md`](docs/stato_poc.md).

## Architettura

Il modello è quello indicato dal capitolato: **comandi e skill** guidano l'LLM,
un **sidecar** Python deterministico esegue parsing e verifica.

```text
 OpenCode ──► comandi (/speccheck-*) ──► skill ──► plugin (tool speccheck_*)
                                                        │  python -m sidecar.cli
                                                        ▼
 diagrammi UC + schede ──► ingest ──► IR ──► lint ──► verify-uc-req ──► report
 requisiti Markdown ────────────────────────────────────┘          (terminale, JSON, HTML)
```

## Struttura della repository

```text
SpecCheck/
├── commands/       comandi OpenCode            ┐
├── skills/         skill OpenCode               │ integrazione con OpenCode:
├── plugins/        plugin OpenCode (API V2)     │ l'installer li copia in .opencode/
├── tools/          tool OpenCode (API V1)       ┘
├── scripts/        installer e avvio del sidecar (Bash e PowerShell)
├── sidecar/        il motore Python: acquisizione, verifica, report
├── tests/          test automatici (pytest)
├── toy-projects/   progetti di collaudo: eanci/ e itrust/
├── docs/           manuali e stato del PoC (bozze)
├── assets/         logo
├── requirements.txt  dipendenze Python
└── pytest.ini        configurazione dei test
```

| Cartella | Perché è separata |
| :--- | :--- |
| `commands/`, `skills/`, `plugins/`, `tools/` | Hanno la stessa struttura di `.opencode/`: l'installer le copia così come sono nel progetto da verificare. |
| `sidecar/` | Contiene **solo** il prodotto: nessun riferimento ai toy project (un test lo verifica). Vedi [`sidecar/README.md`](sidecar/README.md). |
| `toy-projects/` | Tutto ciò che riguarda i progetti di collaudo, compreso il convertitore del corpus eANCI. Vedi [`toy-projects/README.md`](toy-projects/README.md). |
| `tests/` | Un file per componente. Vedi [`tests/README.md`](tests/README.md). |

## Avvio rapido

```bash
# 1. installazione nel progetto da verificare (--venv crea .venv in SpecCheck con le dipendenze)
bash scripts/install-opencode.sh /percorso/progetto --venv --init
# PowerShell: .\scripts\install-opencode.ps1 -Target C:\percorso\progetto -Venv -Init

# 2. uso da OpenCode, nella cartella del progetto
opencode   # poi: /speccheck-ingest  e  /speccheck-uc-req

# 3. oppure dal terminale, nella cartella del progetto
bash /percorso/SpecCheck/scripts/speccheck-sidecar.sh ingest
bash /percorso/SpecCheck/scripts/speccheck-sidecar.sh verify-uc-req --html .speccheck/reports/report.html
```

Guida completa: [`docs/manuale_utente.md`](docs/manuale_utente.md).
Estendere SpecCheck: [`docs/manuale_estensione.md`](docs/manuale_estensione.md).

## Collaudo sui toy project

Ogni toy project ha una versione **sana** (`healthy/`) e una **mozzata**
(`trimmed/`, stessa copia con alcuni casi d'uso e requisiti rimossi): gli errori
della versione mozzata sono prevedibili e dichiarati in `benchmark/truth.json`.

| Progetto | `healthy/` | `trimmed/` |
| :--- | :--- | :--- |
| eANCI (italiano, XMI, 12 UC) | 11 COVERED, 1 PARTIAL (scostamento noto su UC-EA-019) | rimossi UC-EA-012, RNF-DEV-01, RF-DEV-11 → UC-EA-003 PARTIAL, UC-EA-038 MISSING, RF-DEV-02 gold plating |
| iTrust (inglese, PlantUML, 8 UC) | 8 COVERED | rimossi UC33, NFR-03, FR-07 → UC22 PARTIAL, UC28 MISSING, FR-08 traccia pendente |

```bash
cd toy-projects/eanci/trimmed
bash ../../../scripts/speccheck-sidecar.sh verify-uc-req --truth ../benchmark/truth.json --truth-variant trimmed
```

## Sviluppo

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q                                   # test (senza corpus eANCI)
EANCI_PATH=/percorso/eANCI python -m pytest -q        # anche i test del convertitore
```

La CI (`.github/workflows/ci.yml`) esegue i test, il collaudo sui toy project e
una prova dell'installer a ogni pull request verso `main`.
