# UC-EA-009 — LogoutCittadino

- **ID artefatto:** `EA9`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA9.txt` (`sha256: c8277eb84a6d...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_009(UC-EA-009<br/>LogoutCittadino)
  end
  ACT_CITTADINO --> UC_EA_009
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il cittadino si è autenticato nel sistema.

## Flusso principale

1. **[ACT-CITTADINO]** Il cittadino vuole terminare la sessione di lavoro e clicca sul bottone Logout.
2. **[SISTEMA]** Il sistema disconnette il cittadino dal sistema e ritorna alla schermata principale.

## Relazioni e Flussi alternativi

- **Include:** nessuna
- **Estende:** nessuna
- **Alternative:** nessuna

## Postcondizioni

- Il sistema chiude la sessione del cittadino.

## Requisiti di qualità

- Non previsti
