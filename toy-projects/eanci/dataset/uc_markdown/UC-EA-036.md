# UC-EA-036 — RichiestaStatoDiFamiglia

- **ID artefatto:** `EA36`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA36.txt` (`sha256: 0cce3837005b...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_036(UC-EA-036<br/>RichiestaStatoDiFamiglia)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_036
  UC_EA_036 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il Cittadino si è autenticato nel sistema.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino preme sul bottone Stato di famiglia.
2. **[SISTEMA]** Il sistema mostra al cittadino lo stato di famiglia.
3. **[ACT-CITTADINO]** Il cittadino sceglie se stampare o inviare alla propria e-mail lo stato di famiglia.
4. **[SISTEMA]** Il sistema esegue la scelta effettuata dal cittadino.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-036.A01` → `UC-EA-139`: Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- Il sistema esegue un'operazione scelta dal cittadino
- Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti

## Note di normalizzazione

- override manuale: EA36.json
