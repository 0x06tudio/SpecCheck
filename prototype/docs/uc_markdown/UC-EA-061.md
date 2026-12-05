# UC-EA-061 — CardAnnullata

- **ID artefatto:** `EA61`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA61.txt` (`sha256: eda9e7c17a55...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_061(UC-EA-061<br/>CardAnnullata)
    UC_EA_065(UC-EA-065)
  end
  ACT_CITTADINO --> UC_EA_061
  UC_EA_061 -.->|extend| UC_EA_065
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Questo caso d'uso estende IscrizioneCardGiovani e verifica quando un cittadino decide di annullare la card giovani.

## Flusso principale

1. **[ACT-CITTADINO]** Cittadino decide di voler annullare la card giovani e quindi inserisce nel form che la vuole annullare.
2. **[SISTEMA]** Il sistema riceve il form notifica l’avvenuto annullamento della card e ripresenta il form.

## Relazioni e Flussi alternativi

- **Include:** nessuna
- **Estende:** `UC-EA-065`
- **Alternative:** nessuna

## Postcondizioni

- Il sistema ripresenta il form.

## Requisiti di qualità

- Non previsti
