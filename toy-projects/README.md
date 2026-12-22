# toy-projects/ — progetti di collaudo

Due progetti esistenti su cui SpecCheck viene collaudato senza modificare il
codice del sidecar. Hanno la stessa struttura:

```text
<progetto>/
├── healthy/        versione sana: un progetto come quello di un utente
│   ├── .speccheck/config.json          lingua, percorsi, alias degli attori
│   ├── docs/use_cases/                 diagramma + schede dei casi d'uso
│   └── docs/requirements/requirements.md
├── trimmed/        versione mozzata: copia di healthy/ con alcuni UC e requisiti rimossi
└── benchmark/
    ├── truth.json                      esiti attesi di tutte le varianti
    └── requirements_anomalies.md       specifica con anomalie iniettate (contraddizioni, omissioni)
```

| | [`eanci/`](eanci/README.md) | [`itrust/`](itrust/README.md) |
| :--- | :--- | :--- |
| Origine | corpus COEST eANCI, convertito da `eanci/converter/` | scenari COEST iTrust riscritti a mano |
| Lingua | italiano | inglese |
| Diagramma | XMI | PlantUML |
| Tracciamento | inferito dal testo | dichiarato (`- **Source:** UC1`) |

## Le tre varianti

| Variante | Casi d'uso | Requisiti | Scopo |
| :--- | :--- | :--- | :--- |
| `healthy` | `healthy/` | `healthy/` | nessun errore atteso |
| `trimmed` | `trimmed/` | `trimmed/` | errori prevedibili per rimozione: UC senza requisiti, requisiti senza UC, tracce pendenti |
| `anomalous` | `healthy/` | `benchmark/requirements_anomalies.md` | errori non ottenibili per rimozione, in particolare le **contraddizioni** |

`benchmark/truth.json` elenca per ogni variante i percorsi, gli UC e i
requisiti rimossi, gli esiti attesi per UC (`expected_<variante>_status`), i
collegamenti attesi (`matched_reqs_<variante>`), il gold plating e le tracce
pendenti attese. `tests/test_toy_projects.py` controlla tutte le combinazioni.

## Comandi

Dalla cartella della variante (`healthy/` o `trimmed/`):

```bash
S=../../../scripts/speccheck-sidecar.sh
bash $S ingest && bash $S lint
bash $S verify-uc-req                                                     # report delle discrepanze
bash $S verify-uc-req --truth ../benchmark/truth.json --truth-variant healthy   # da healthy/: confronto con gli esiti attesi
bash $S verify-uc-req --truth ../benchmark/truth.json --truth-variant trimmed   # da trimmed/
bash $S verify-uc-req --requirements ../benchmark/requirements_anomalies.md \
  --truth ../benchmark/truth.json --truth-variant anomalous                     # solo da healthy/
```
