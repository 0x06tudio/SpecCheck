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

## Panoramica del progetto

Con la diffusione dello sviluppo assistito da Large Language Models (*agentic coding*), la generazione del codice sorgente ha raggiunto velocità elevate, spostando il vero collo di bottiglia dalla scrittura alla **verifica** della correttezza semantica e funzionale rispetto alle specifiche iniziali.

**SpecCheck** estende l'agente di *harness* **OpenCode** con un sistema di controllo della tracciabilità. Non genera codice: verifica in modo strutturato che

1. ogni **caso d'uso** trovi corrispondenza nelle **specifiche dei requisiti**;
2. il **codice sorgente** implementi il comportamento dei **requisiti** (fase MVP).

> **Stato: Proof of Concept (RTB, 18/12/2026).** Il PoC copre acquisizione dei
> casi d'uso, confronto deterministico/semantico casi d'uso → requisiti,
> dashboard a terminale (e HTML) e integrazione OpenCode con installazione
> unificata. Il confronto requisiti → codice è previsto per l'MVP.
> Dettaglio in [`docs/stato_poc.md`](docs/stato_poc.md).

---

## Architettura

SpecCheck segue il modello "comandi + skill + eseguibile di appoggio" indicato
dal capitolato (come OpenSpec): l'LLM orchestra, un **sidecar** deterministico
in Python esegue parsing e verifica.

| Componente | Ruolo |
| :--- | :--- |
| **Skill** (`skills/`) | Workflow per l'agente: quando e come usare i tool, come interpretare gli esiti, acquisizione sperimentale da immagini. |
| **Comandi** (`commands/`) | `/speccheck-init`, `/speccheck-ingest`, `/speccheck-uc-req`, `/speccheck-dashboard`. |
| **Plugin** (`plugins/speccheck.ts`) | Registra i tool `speccheck_init`, `speccheck_parse_artifacts`, `speccheck_lint`, `speccheck_show`, `speccheck_uc_req` e li collega al sidecar (handshake di versione del protocollo). |
| **Sidecar** (`prototype/speccheck`, `scripts/speccheck-sidecar.*`) | CLI one-shot: acquisizione → rappresentazione intermedia (IR) → controlli → verifica → dashboard/JSON/HTML. |
| **Installer** (`scripts/install-opencode.*`) | Installazione unitaria in un progetto o globale, con ambiente Python opzionale. |

```text
 diagrammi UC (.mmd .puml .xmi .png*)      requisiti (.md)
 schede UC (.md)                                 │
        │  ingest (parser deterministici)        │
        ▼                                        ▼
   IR JSON validata ──► lint ──► verify-uc-req (scoping + regole + NLI opz.)
   (.speccheck/ir.json)                          │
                                                 ▼
                          dashboard terminale · report JSON · report HTML
```
`*` immagini: trascrizione sperimentale tramite il modello (skill `speccheck-ingest`).

### Indipendenza dal progetto analizzato

Il prodotto non contiene vocabolario di un progetto specifico (un test lo
verifica): lingua (italiano/inglese, rilevata automaticamente), pattern degli
identificativi, percorsi e alias degli attori sono configurati in
`.speccheck/config.json` nel progetto esterno; ruoli degli attori e nomi dei
casi d'uso vengono ricavati dal modello acquisito. Il PoC è validato su due
progetti diversi:

| Progetto | Lingua | Formati | Esito sulla specifica con anomalie |
| --- | --- | --- | --- |
| eANCI (12 UC dev) | italiano | XMI + schede Markdown | accuracy 100% (6 COVERED, 3 PARTIAL, 2 CONTRADICTION, 1 MISSING, 2 gold plating); 11/12 sulla specifica pulita |
| iTrust (8 UC) | inglese | PlantUML + schede Markdown, tracciamento dichiarato | accuracy 100% (3/2/2/1, 1 gold plating, 1 traccia pendente); 8/8 sulla specifica pulita |

---

## Struttura della repository

```text
SpecCheck/
├── assets/          # Logo e risorse grafiche
├── commands/        # Comandi OpenCode (/speccheck-*)
├── docs/            # Manuale utente, manuale di estensione, stato del PoC
├── plugins/         # Plugin OpenCode (API V2)
├── prototype/       # Sidecar Python, test, dataset eANCI e progetti di collaudo (examples/eanci, examples/itrust)
├── scripts/         # Installer e wrapper del sidecar (Bash/PowerShell)
├── skills/          # Skill OpenCode
└── tools/           # Tool per OpenCode V1 (compatibilità)
```

## Avvio rapido

```bash
# 1. Installazione nel progetto da verificare (crea .venv in SpecCheck)
bash scripts/install-opencode.sh /percorso/progetto --venv --init
# PowerShell: .\scripts\install-opencode.ps1 -Target C:\percorso\progetto -Venv -Init

# 2. Uso da OpenCode, nella cartella del progetto
opencode   # poi: /speccheck-ingest  e  /speccheck-uc-req

# 3. Oppure direttamente dal terminale (sidecar)
cd /percorso/progetto
bash /percorso/SpecCheck/scripts/speccheck-sidecar.sh ingest
bash /percorso/SpecCheck/scripts/speccheck-sidecar.sh verify-uc-req --html .speccheck/reports/report.html
```

Guida completa: [`docs/manuale_utente.md`](docs/manuale_utente.md).
Estendere SpecCheck (nuovi formati, lingue, tool): [`docs/manuale_estensione.md`](docs/manuale_estensione.md).

## Verifica del PoC

```bash
python -m pip install -r prototype/requirements.txt
python prototype/scripts/check.py     # coerenza del dataset eANCI versionato
python -m pytest -q                   # test unitari, di integrazione e di portabilità
```

Senza i sorgenti originali eANCI la suite esegue 57 test e ne salta 21 (quelli
che richiedono `EANCI_PATH`); con `EANCI_PATH` impostato vengono eseguiti tutti
i 78 test. Dettagli e benchmark: [`prototype/README.md`](prototype/README.md).
