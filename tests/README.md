# tests/ — test automatici

Dalla radice del repository:

```bash
python -m pytest -q                                  # 63 test eseguiti, 20 saltati
EANCI_PATH=/percorso/eANCI python -m pytest -q       # 83 test, compresi quelli sul corpus eANCI originale
```

`pytest.ini` mette nel percorso di import la radice (pacchetto `sidecar`) e
`toy-projects/eanci/` (pacchetto `converter`). Un file per componente:

| File | Test | Cosa verifica |
| :--- | ---: | :--- |
| `test_ingest.py` | 15 | Parser dei casi d'uso (Mermaid, `usecase-beta`, PlantUML, XMI, schede Markdown in italiano e inglese, cartelle miste con file non validi, provenienza VLM, ID configurabili) e dei requisiti (formati, tracce dichiarate, ID duplicati). |
| `test_model.py` | 4 | IR valida e differenze tra acquisizioni, controlli di lint, rilevamento e neutralizzazione della *prompt injection*. |
| `test_verify.py` | 5 | Motore di verifica: nessun vocabolario dei toy project nel sidecar, rilevamento della lingua, robustezza a un NLI "ostile", dashboard a terminale. |
| `test_semantic.py` | 15 | Algoritmi semantici: scelta del dispositivo e uso del modello NLI (con modelli simulati), diagnosi per obbligo, metriche di classificazione, retrieval ibrido e comando sperimentale `compare-uc-req`. |
| `test_cli.py` | 5 | Comandi della CLI su un progetto esterno (`init`, `ingest`, `lint`, `show`, `export`, `verify-uc-req`, `dashboard`), codici di uscita, errori JSON, avvio senza le dipendenze del convertitore. |
| `test_toy_projects.py` | 14 | Collaudo: per eANCI e iTrust, le varianti `healthy`, `trimmed` e `anomalous` danno gli esiti di `benchmark/truth.json`; `trimmed` è `healthy` meno le rimozioni dichiarate; il progetto `healthy` di eANCI coincide con il dataset. |
| `test_eanci_dataset.py` | 5 | Dataset eANCI versionato: numeri attesi della conversione, baseline BM25, schema, diagrammi e schede presenti, metadati portabili. |
| `test_eanci_converter.py` | 20 | Convertitore sul corpus eANCI originale (casi particolari del parsing, round-trip Mermaid/XMI/Markdown). Saltati senza `EANCI_PATH`. |

L'unico scostamento noto dalla ground truth (UC-EA-019 `PARTIAL` invece di
`COVERED` nella variante sana di eANCI) è dichiarato in
`test_toy_projects.py`.
