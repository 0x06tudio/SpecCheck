# Esempio di progetto esterno: iTrust (sottoinsieme)

Questa cartella simula un **progetto esterno** su cui SpecCheck viene usato
senza alcuna modifica al codice del prodotto. Serve a dimostrare che il PoC è
*project-agnostic*: lingua diversa (inglese), formato del diagramma diverso
(PlantUML invece di Mermaid/XMI), convenzioni di identificativi diverse
(`UC1`, `FR-01`, `NFR-02`) e tracciamento dichiarato nei requisiti
(`- **Source:** UC1`).

I contenuti sono riscritti a partire dagli scenari testuali del dataset
pubblico iTrust (raccolta CoEST): 8 casi d'uso, 11 requisiti.

```text
itrust/
├── .speccheck/config.json            # configurazione di progetto (lingua, alias attori)
├── docs/use_cases/itrust_use_cases.puml   # diagramma PlantUML (attori, include, generalizzazione)
├── docs/use_cases/UC*.md             # schede testuali dei casi d'uso (inglese)
├── docs/requirements/requirements.md # specifica pulita
└── benchmark/
    ├── requirements_anomalies.md     # specifica con anomalie iniettate
    └── truth.json                    # esiti attesi
```

## Prova rapida

Dalla cartella `prototype/` (con `PYTHONPATH` che punta a `prototype/`), oppure
tramite gli script sidecar dalla radice del repository:

```bash
cd prototype/examples/itrust
export PYTHONPATH=../..            # PowerShell: $env:PYTHONPATH = "..\.."
python -m speccheck.cli ingest                      # IR in .speccheck/ir.json
python -m speccheck.cli lint                        # controlli sul modello
python -m speccheck.cli verify-uc-req               # specifica pulita: 8/8 COVERED
python -m speccheck.cli verify-uc-req \
  --requirements benchmark/requirements_anomalies.md \
  --truth benchmark/truth.json --truth-field matched_reqs_anomalous \
  --html .speccheck/reports/itrust.html
```

Esiti attesi sulla specifica con anomalie: `COVERED=3`, `PARTIAL=2`,
`CONTRADICTION=2`, `MISSING=1`, un requisito `GOLD_PLATING` (`FR-90`) e una
traccia pendente (`FR-91` dichiara `UC99`, inesistente). Gli stessi esiti si
ottengono anche con `--no-declared-traces` (solo tracciamento inferito).

Come per eANCI, è un benchmark di sviluppo: dimostra la portabilità della
pipeline, non una stima di accuratezza su specifiche reali.
