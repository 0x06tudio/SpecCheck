# eANCI

Sistema di anagrafe comunale del corpus COEST eANCI (Gethers et al., 2011),
in italiano. L'uso del materiale è stato approvato dal committente. Il corpus
originale (casi d'uso RTF, classi Java, link UC → codice) **non** è nel
repository: il convertitore lo trasforma nei file qui sotto.

```text
eanci/
├── healthy/      i 12 UC del sottoinsieme dev (eanci_dev.xmi + 12 schede) e la specifica sana
├── trimmed/      healthy/ senza UC-EA-012, RNF-DEV-01 e RF-DEV-11
├── benchmark/
│   ├── truth.json                 esiti attesi (healthy, trimmed, anomalous)
│   ├── requirements_anomalies.md  specifica con anomalie iniettate
│   └── code_truth.json            classi Java attese per i 12 UC dev (per l'MVP: requisiti → codice)
├── dataset/      tutti i 139 UC convertiti (output del convertitore, non si modifica a mano)
└── converter/    codice del convertitore e correzioni manuali
```

## Versione mozzata

| Rimosso | Effetto atteso |
| :--- | :--- |
| `UC-EA-012` ModificaEMailAmministratore (diagramma e scheda) | `RF-DEV-02` non deriva più da alcun UC → **gold plating**; l'attore Amministratore resta senza casi d'uso → avviso `ISOLATED_ACTOR` di lint |
| `RNF-DEV-01` vincoli su username e password | `UC-EA-003` → **PARTIAL** |
| `RF-DEV-11` segnalazione smarrimento | `UC-EA-038` → **MISSING** |

Scostamento noto, in entrambe le versioni: `UC-EA-019` risulta `PARTIAL`
invece di `COVERED` perché una precondizione non è riportata nei requisiti.

## Dataset e convertitore

| Percorso | Contenuto |
| :--- | :--- |
| `dataset/uc.jsonl` | 139 casi d'uso normalizzati (formato `sidecar/schema/uc.schema.json`) |
| `dataset/req.jsonl` | 876 requisiti atomici derivati dai casi d'uso |
| `dataset/links.jsonl`, `split.json` | 567 link gold UC → classe (39 UC, 55 classi); split `dev`/`test` 12/27 con seed 42 |
| `dataset/manifest.json`, `issues.json`, `manual_review.json` | hash delle sorgenti, avvisi del parser, UC bloccati (nessuno) |
| `dataset/diagrams/` | `mermaid/` (139 diagrammi) e `xmi/eanci_all.xmi` |
| `dataset/uc_markdown/` | 139 schede Markdown con indice |
| `dataset/retrieval_baseline/` | baseline BM25 UC → codice ([README](dataset/retrieval_baseline/README.md)) |
| `converter/` | conversione RTF → testo → record, derivazione dei requisiti, scrittori Mermaid/XMI/Markdown |
| `converter/overrides/`, `manual_includes.json` | 33 correzioni manuali verificate sul testo originale ([README](converter/overrides/README.md)) e nomi di UC scritti male nel corpus |

Rigenerazione, dalla radice del repository (il corpus deve contenere `uc/`,
`cc/`, `answer_req_code.xml`, `AnswerSet.csv`):

```bash
python toy-projects/eanci/converter all --eanci /percorso/eANCI   # riscrive dataset/ e healthy/docs/use_cases/
python -m pytest -q tests/test_eanci_dataset.py tests/test_toy_projects.py
```

Con lo stesso corpus il risultato è identico byte per byte ai file versionati.
`--help` elenca i singoli passi (`ingest`, `normalize`, `diagram`, …).
