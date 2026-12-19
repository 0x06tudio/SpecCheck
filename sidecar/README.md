# sidecar/ — il motore di SpecCheck

Pacchetto Python eseguito da plugin, comandi e script come
`python -m sidecar.cli <comando>` (con la radice del repository nel
`PYTHONPATH`). È un eseguibile *one-shot*: legge i file del progetto, scrive il
risultato su terminale o in JSON ed esce con un codice stabile
(0 ok, 1 errore di input, 2 validazione fallita, 3 discrepanze).

Non contiene nulla di specifico dei toy project: tutto ciò che dipende dal
progetto analizzato sta nel suo `.speccheck/config.json`.

## Flusso

```text
ingest/  ──► model/  ──► compare/  ──► report/
parser       IR, lint     verifica      terminale, HTML
```

## Moduli

| File | Cosa fa |
| :--- | :--- |
| `cli.py` | Comandi `version`, `init`, `ingest`, `lint`, `show`, `export`, `verify-uc-req`, `dashboard`; codici di uscita ed errori JSON (`E_...`). |
| `experiments.py` | Comandi sperimentali `compare-uc-req` (retrieval ibrido) e `diagnose-uc-req` (diagnosi NLI) per misurare gli algoritmi semantici. |
| `config.py` | Legge `.speccheck/config.json` risalendo dalla cartella corrente: percorsi, lingua, pattern degli ID, alias degli attori, opzioni di verifica. |
| `security.py` | Rileva e neutralizza tentativi di *prompt injection* nei testi acquisiti. |
| `ingest/diagrams.py` | Parser dei casi d'uso: Mermaid, PlantUML, XMI e schede Markdown; `load_model()` legge file o cartelle e fonde diagramma e scheda dello stesso UC. |
| `ingest/requirements_markdown.py` | Parser dei requisiti Markdown, con tracce dichiarate (`Fonte:` / `Source:`) e tipo (funzionale o no). |
| `model/ir.py` | Rappresentazione intermedia (IR) di progetto e differenze tra due acquisizioni. |
| `model/lint.py` | Controlli sul modello: cicli, riferimenti pendenti, attori isolati, sezioni mancanti. |
| `lang/lexicon.py` | Lessici italiano e inglese (stopword, stemmer, sinonimi, negazioni…) e rilevamento della lingua. |
| `compare/verify.py` | Motore di verifica casi d'uso → requisiti: individua i requisiti di ogni UC, valuta ogni obbligo, classifica COVERED / PARTIAL / CONTRADICTION / MISSING e segnala gold plating e tracce pendenti. |
| `compare/entailment.py` | Valutatore NLI opzionale (modelli `transformers`). |
| `compare/trace.py` | Diagnosi NLI per singolo obbligo (usata da `diagnose-uc-req`) e metriche di classificazione. |
| `compare/ground_truth.py` | Lettura della ground truth dei benchmark (esiti attesi per variante) e metriche sui collegamenti. |
| `retrieve/bm25.py` | BM25 senza dipendenze esterne. |
| `retrieve/hybrid.py` | Retrieval ibrido BM25 + embedding opzionali (`sentence-transformers`). |
| `report/dashboard.py` | Dashboard a terminale del report di verifica e dei risultati di lint. |
| `report/html.py` | Report HTML autocontenuto. |
| `schema/` | Contratti dati: `uc.schema.json` (un caso d'uso) e `ir.schema.json` (IR di progetto). |

Le dipendenze opzionali (`transformers`, `sentence-transformers`) servono
solo con `--nli-model` e `--semantic-model`; senza, il motore è interamente
deterministico.
