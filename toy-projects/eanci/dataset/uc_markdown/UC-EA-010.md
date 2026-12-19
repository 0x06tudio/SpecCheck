# UC-EA-010 — LogoutImpiegato

- **ID artefatto:** `EA10`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA10.txt` (`sha256: 93bcd1f0f8ea...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_IMPIEGATO([ACT-IMPIEGATO])
  subgraph SYS["eANCI"]
    UC_EA_010(UC-EA-010<br/>LogoutImpiegato)
  end
  ACT_IMPIEGATO --> UC_EA_010
```

## Attori

- **Principali:** `ACT-IMPIEGATO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- L’impiegato si è autenticato nel sistema.

## Flusso principale

1. **[ACT-IMPIEGATO]** L'impiegato vuole terminare la sessione di lavoro e clicca sul bottone Logout.
2. **[SISTEMA]** Il sistema disconnette l'impiegato dal sistema e ritorna alla schermata principale.

## Relazioni e Flussi alternativi

- **Include:** nessuna
- **Estende:** nessuna
- **Alternative:** nessuna

## Postcondizioni

- Il sistema chiude la sessione dell'impiegato.

## Requisiti di qualità

- Non previsti
