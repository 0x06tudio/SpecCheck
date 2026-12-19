# UC-EA-016 — ModificaPasswordAmministratore

- **ID artefatto:** `EA16`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA16.txt` (`sha256: a9fca080d2a8...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_AMMINISTRATORE([ACT-AMMINISTRATORE])
  subgraph SYS["eANCI"]
    UC_EA_016(UC-EA-016<br/>ModificaPasswordAmministratore)
    UC_EA_138(UC-EA-138)
    UC_EA_139(UC-EA-139)
  end
  ACT_AMMINISTRATORE --> UC_EA_016
  UC_EA_016 -.->|include| UC_EA_138
  UC_EA_016 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-AMMINISTRATORE`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- L’ amministratore si è autenticato nel sistema.

## Flusso principale

1. **[ACT-AMMINISTRATORE]** L'amministratore vuole modificare la password e preme il bottone modifica password.
2. **[SISTEMA]** Il sistema visualizza il form per l'inserimento della vecchia password.
3. **[ACT-AMMINISTRATORE]** L’amministratore inserisce la vecchia password, la nuova password e preme il tasto di conferma.
4. **[SISTEMA]** Il sistema notifica che la password è stata modificata.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-138`, `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-016.A01` → `UC-EA-138`: Nel caso in cui l’amministratore inserisce una password minore di 8 caratteri oppure la vecchia password è errata, il sistema chiama il caso d’uso DatiErrati
  - `UC-EA-016.A02` → `UC-EA-139`: Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- La password è modificata
- Nel caso in cui l’amministratore inserisce una password minore di 8 caratteri oppure la vecchia password è errata, il sistema chiama il caso d’uso DatiErrati
- Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti
