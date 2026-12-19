# UC-EA-139 — ServizioNonDisponibile

- **ID artefatto:** `EA139`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA139.txt` (`sha256: 05119ff15769...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_139(UC-EA-139<br/>ServizioNonDisponibile)
  end
  ACT_CITTADINO --> UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Questo caso d'uso estende i casi d'uso, e gestisce i casi eccezionali di failure a causa di problemi tecnici.

## Flusso principale

1. **[SISTEMA]** Il sistema mostra un messaggio al video del terminale indicante che non è possibile effettuare la richiesta.
2. **[ACT-CITTADINO]** Cittadino legge il messaggio di notifica.
3. **[SISTEMA]** Il sistema ripresenta il form di input.

## Relazioni e Flussi alternativi

- **Include:** nessuna
- **Estende:** nessuna
- **Alternative:** nessuna

## Postcondizioni

- Il form input è ripresentato.

## Requisiti di qualità

- Non previsti
