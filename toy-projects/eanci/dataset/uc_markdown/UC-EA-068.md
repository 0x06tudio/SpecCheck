# UC-EA-068 — NewsAnnullato

- **ID artefatto:** `EA68`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA68.txt` (`sha256: c822135ceb22...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_068(UC-EA-068<br/>NewsAnnullato)
    UC_EA_066(UC-EA-066)
  end
  ACT_CITTADINO --> UC_EA_068
  UC_EA_068 -.->|extend| UC_EA_066
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Questo caso d'uso estende IscrizioneNewsInformagiovani e si verifica quando un cittadino decide di annullare le news di informagiovani.

## Flusso principale

1. **[ACT-CITTADINO]** Cittadino decide di voler annullare le news di informagiovani e quindi inserisce nel form che la vuole annullare.
2. **[SISTEMA]** Il sistema riceve il form notifica l’avvenuto annullamento delle news e ripresenta il form.

## Relazioni e Flussi alternativi

- **Include:** nessuna
- **Estende:** `UC-EA-066`
- **Alternative:** nessuna

## Postcondizioni

- Il sistema ripresenta il form.

## Requisiti di qualità

- Non previsti
