# UC-EA-012 — ModificaEMailAmministratore

- **ID artefatto:** `EA12`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA12.txt` (`sha256: 81727c903619...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_AMMINISTRATORE([ACT-AMMINISTRATORE])
  subgraph SYS["eANCI"]
    UC_EA_012(UC-EA-012<br/>ModificaEMailAmministratore)
    UC_EA_138(UC-EA-138)
    UC_EA_139(UC-EA-139)
  end
  ACT_AMMINISTRATORE --> UC_EA_012
  UC_EA_012 -.->|include| UC_EA_138
  UC_EA_012 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-AMMINISTRATORE`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- L'amministratore si è autenticato nel sistema.

## Flusso principale

1. **[ACT-AMMINISTRATORE]** L'amministratore accede al form di modifica e-mail.
2. **[SISTEMA]** Il sistema mostra il form l'inserimento della nuova e-mail.
3. **[ACT-AMMINISTRATORE]** L'amministratore inserisce la nuova email e preme il tasto di conferma.
4. **[SISTEMA]** Il sistema aggiorna la nuova e-mail.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-138`, `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-012.A01` → `UC-EA-138`: Il sistema salva la nuova e-mail. ➢ Il sistema rileva un errore e richiama il caso d'uso DatiErrati
  - `UC-EA-012.A02` → `UC-EA-139`: Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- Il sistema salva la nuova e-mail. ➢ Il sistema rileva un errore e richiama il caso d'uso DatiErrati
- Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti
