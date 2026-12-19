# iTrust (sottoinsieme)

Sistema di cartelle cliniche del corpus COEST iTrust, in inglese: 8 casi d'uso
e 11 requisiti riscritti a mano dagli scenari pubblici. Mostra che SpecCheck
funziona senza modifiche al codice con un'altra lingua, un altro formato di
diagramma (PlantUML), altri identificativi (`UC1`, `FR-01`, `NFR-02`) e
tracciamento dichiarato nei requisiti (`- **Source:** UC1`).

```text
itrust/
├── healthy/      itrust_use_cases.puml + 8 schede UC*.md + specifica sana
├── trimmed/      healthy/ senza UC33, NFR-03 e FR-07
└── benchmark/
    ├── truth.json                  esiti attesi (healthy, trimmed, anomalous)
    └── requirements_anomalies.md   specifica con anomalie iniettate
```

## Versione mozzata

| Rimosso | Effetto atteso |
| :--- | :--- |
| `UC33` Refer patient (diagramma e scheda) | `FR-08` dichiara `Source: UC33`, che non esiste più → **traccia pendente** |
| `NFR-03` vincoli sugli appuntamenti | `UC22` → **PARTIAL** |
| `FR-07` elenco pazienti | `UC28` → **MISSING** |

La specifica con anomalie dà 3 COVERED, 2 PARTIAL, 2 CONTRADICTION, 1 MISSING,
il gold plating `FR-90` e la traccia pendente `FR-91`.
