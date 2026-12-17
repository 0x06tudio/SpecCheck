# Manuale di estensione — SpecCheck (PoC)

Guida per chi vuole aggiungere formati, lingue, regole di confronto o tool.
Il principio guida è la separazione tra **ragionamento probabilistico**
(skill/LLM) ed **esecuzione deterministica** (sidecar): tutto ciò che deve
essere ripetibile e testabile va nel sidecar Python.

## 1. Mappa dei moduli

```text
prototype/speccheck/
├── cli.py                    # comandi di prodotto, codici di uscita, errori strutturati
├── config.py                 # .speccheck/config.json (default + merge)
├── ingest/
│   ├── diagrams.py           # Mermaid, PlantUML, XMI, schede Markdown, load_model()
│   └── requirements_markdown.py  # requisiti Markdown, tracce dichiarate
├── model/
│   ├── ir.py                 # rappresentazione intermedia di progetto + diff incrementale
│   └── lint.py               # controlli di completezza/coerenza (codici stabili)
├── lang/lexicon.py           # profili linguistici (it, en) + rilevamento lingua
├── compare/
│   ├── verify.py             # motore UC → requisiti (scoping, regole, NLI opzionale)
│   ├── trace.py, entailment.py   # diagnosi NLI sperimentale e metriche
├── retrieve/                 # BM25 e retrieval ibrido (embedding opzionali)
├── report/                   # dashboard terminale, HTML, export Markdown/Mermaid/XMI
├── security.py               # rilevamento prompt injection
├── schema/                   # uc.schema.json, ir.schema.json (contratti dati)
├── experiments.py            # compare-uc-req / diagnose-uc-req (benchmark)
└── datasets/eanci/           # preparazione del toy project eANCI (fuori dal prodotto)
```

Contratti dati: `schema/uc.schema.json` (record per caso d'uso),
`schema/ir.schema.json` (IR di progetto) e il report di `verify-uc-req`
(`schema_version`, `protocol`). Una modifica incompatibile richiede di
aumentare la versione maggiore del protocollo (`speccheck/__init__.py`) e il
controllo `SUPPORTED_PROTOCOL_MAJOR` del plugin.

## 2. Aggiungere un formato di ingresso

1. Scrivere in `ingest/diagrams.py` una funzione `parse_<formato>_diagram(text,
   source_path, base_dir) -> ParsedDiagram` che produca record tramite
   `_assemble()` (nodi, attori, archi classificati) o `_base_record()`.
2. Registrare l'estensione in `SUPPORTED_SUFFIXES` e in `_parse_file()`.
3. Impostare `provenance` (`format`, `extraction_method`, `confidence`) e, se il
   formato è nuovo, aggiungerlo agli `enum` di `uc.schema.json`/`ir.schema.json`.
4. Aggiungere test con un esempio minimo e con un errore di sintassi
   (l'acquisizione di una cartella deve proseguire registrando l'errore).

## 3. Aggiungere una lingua

Creare un nuovo `Lexicon` in `lang/lexicon.py` e registrarlo in `LEXICONS`:
stopword, suffissi dello stemmer, sinonimi (sugli stem), token generici,
marcatori di contraddizione/omissione, guardie di stato negate, concetti di
conferma/unicità, modelli per i conflitti sugli attori. Il motore di verifica
non va modificato. Aggiungere un esempio di progetto e un test come
`tests/test_project_agnostic.py`.

**Regola**: nei moduli `compare/verify.py` e `lang/lexicon.py` non devono
comparire termini di un progetto specifico; il test
`test_engine_has_no_project_specific_vocabulary` lo controlla.

## 4. Aggiungere o modificare una regola di verifica

Le regole sono in `compare/verify.py::_evaluate_obligation` (per obbligo) e
nelle funzioni `_check_actor_conflicts` / `_check_clause_negation_conflicts`
(per caso d'uso). Ogni regola deve:

- basarsi su concetti del `Lexicon` o su elementi del modello
  (`VerificationContext`), mai su parole di dominio;
- restituire un esito con `reason` leggibile;
- mantenere al 100% i benchmark di regressione di eANCI e iTrust
  (`tests/test_vertical_flow.py`, `tests/test_project_agnostic.py`).

## 5. Aggiungere un tool OpenCode

1. Implementare il comando nel sidecar (`cli.py`), con `--format json` e
   codici di uscita coerenti.
2. Aggiungere una voce all'array `TOOLS` di `plugins/speccheck.ts`
   (nome, descrizione, proprietà JSON Schema, funzione `build` degli argomenti).
3. Documentare quando usarlo nella skill pertinente (`skills/*/SKILL.md`) ed
   eventualmente creare un comando in `commands/`.
4. Reinstallare con `scripts/install-opencode.*`.

## 6. Test e qualità

```bash
python -m pytest -q                                   # suite completa
EANCI_PATH=/percorso/eANCI python -m pytest -q        # include i test sul corpus originale
python -m speccheck.datasets.eanci all --eanci "$EANCI_PATH"   # rigenera il dataset (da prototype/)
python prototype/scripts/check.py                     # coerenza del dataset versionato
```

La CI (`.github/workflows/ci.yml`) esegue controlli del dataset, test e una
prova del sidecar sui due progetti di esempio a ogni pull request verso `main`.
