# UC-EA-070 — PrenotazioneColloquioAnnullato

- **ID artefatto:** `EA70`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA70.txt` (`sha256: 7b6962dcfbb6...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_070(UC-EA-070<br/>PrenotazioneColloquioAnnullato)
    UC_EA_069(UC-EA-069)
  end
  ACT_CITTADINO --> UC_EA_070
  UC_EA_070 -.->|extend| UC_EA_069
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Questo caso d'uso estende PrenotazioneColloquio e verifica quando un cittadino decide di annullare la prenotazione del colloquio.

## Flusso principale

1. **[ACT-CITTADINO]** Cittadino decide di voler annullare la prenotazione del colloquio e quindi inserisce nel form che la vuole annullare.
2. **[SISTEMA]** Il sistema riceve il form notifica l’avvenuto annullamento della prenotazione del colloquio e ripresenta il form.

## Relazioni e Flussi alternativi

- **Include:** nessuna
- **Estende:** `UC-EA-069`
- **Alternative:** nessuna

## Postcondizioni

- Il sistema ripresenta il form.

## Requisiti di qualità

- Non previsti
