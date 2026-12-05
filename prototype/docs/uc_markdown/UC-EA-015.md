# UC-EA-015 — ModificaImpiegato

- **ID artefatto:** `EA15`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA15.txt` (`sha256: c32dc4d32e49...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_AMMINISTRATORE([ACT-AMMINISTRATORE])
  subgraph SYS["eANCI"]
    UC_EA_015(UC-EA-015<br/>ModificaImpiegato)
    UC_EA_024(UC-EA-024)
    UC_EA_139(UC-EA-139)
  end
  ACT_AMMINISTRATORE --> UC_EA_015
  UC_EA_015 -.->|include| UC_EA_024
  UC_EA_015 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-AMMINISTRATORE`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- L'amministratore si è autenticato nel sistema.
- Questo caso d’uso include RicercaImpiegato e si verifica quando il l'amministratore vuole modificare un impiegato

## Flusso principale

1. **[ACT-AMMINISTRATORE]** L'amministratore preme il pulsante di modifica impiegato.
2. **[SISTEMA]** Il sistema mostra un form per la modifica del impiegato.
3. **[ACT-AMMINISTRATORE]** L'amministratore inserisce i dati.
4. **[SISTEMA]** Il sistema salva le modifiche apportate.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-024`, `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-015.A01` → `UC-EA-139`: Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- Il sistema modifica l' impiegato
- Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti
