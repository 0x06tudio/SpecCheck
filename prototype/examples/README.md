# Progetti di collaudo

Ogni sottocartella simula un **progetto esterno** su cui SpecCheck viene
installato e usato senza modifiche al codice. Struttura comune:

```text
<progetto>/
├── .speccheck/config.json        # lingua, percorsi, alias degli attori
├── docs/use_cases/               # diagrammi (XMI, PlantUML, Mermaid) + schede UC Markdown
├── docs/requirements/            # specifica dei requisiti (versione pulita)
└── benchmark/                    # specifica con anomalie iniettate + ground truth
```

| Progetto | Lingua | Diagramma | Tracciamento | Origine |
| --- | --- | --- | --- | --- |
| [`eanci/`](eanci/README.md) | italiano | XMI | inferito | dataset COEST eANCI, convertito dalla pipeline `speccheck.datasets.eanci` |
| [`itrust/`](itrust/README.md) | inglese | PlantUML | dichiarato (`Source:`) | dataset COEST iTrust, riscritto a mano |

Comandi identici per entrambi, dalla cartella del progetto:

```bash
export PYTHONPATH=../..
python -m speccheck.cli ingest && python -m speccheck.cli lint
python -m speccheck.cli verify-uc-req
python -m speccheck.cli verify-uc-req --requirements benchmark/requirements_anomalies.md \
  --truth benchmark/truth.json --truth-field matched_reqs_anomalous --html .speccheck/reports/report.html
```

Per la prova in OpenCode copiare la cartella fuori dalla repo e installarvi
SpecCheck: `cp -r eanci ~/eanci-demo && bash ../../scripts/install-opencode.sh ~/eanci-demo --venv`.
