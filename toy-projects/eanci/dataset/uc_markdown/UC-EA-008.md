# UC-EA-008 — LogoutAmministratore

- **ID artefatto:** `EA8`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA8.txt` (`sha256: dbdef3e5f619...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_AMMINISTRATORE([ACT-AMMINISTRATORE])
  subgraph SYS["eANCI"]
    UC_EA_008(UC-EA-008<br/>LogoutAmministratore)
  end
  ACT_AMMINISTRATORE --> UC_EA_008
```

## Attori

- **Principali:** `ACT-AMMINISTRATORE`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- L’amministratore si è autenticato nel sistema.

## Flusso principale

1. **[ACT-AMMINISTRATORE]** L'amministratore vuole terminare la sessione di lavoro e clicca sul bottone Logout.
2. **[SISTEMA]** Il sistema disconnette l'amministratore dal sistema e ritorna alla schermata principale.

## Relazioni e Flussi alternativi

- **Include:** nessuna
- **Estende:** nessuna
- **Alternative:** nessuna

## Postcondizioni

- Il sistema chiude la sessione dell'amministratore.

## Requisiti di qualità

- Non previsti
