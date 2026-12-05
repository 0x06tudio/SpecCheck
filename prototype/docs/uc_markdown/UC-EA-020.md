# UC-EA-020 — RecuperoPasswordAmministratore

- **ID artefatto:** `EA20`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA20.txt` (`sha256: 276c8dfaf298...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_AMMINISTRATORE([ACT-AMMINISTRATORE])
  subgraph SYS["eANCI"]
    UC_EA_020(UC-EA-020<br/>RecuperoPasswordAmministratore)
    UC_EA_138(UC-EA-138)
    UC_EA_139(UC-EA-139)
  end
  ACT_AMMINISTRATORE --> UC_EA_020
  UC_EA_020 -.->|include| UC_EA_138
  UC_EA_020 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-AMMINISTRATORE`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- L'amministratore ha accesso al sistema

## Flusso principale

1. **[ACT-AMMINISTRATORE]** L'amministratore ha dimenticato la password e preme il bottone recupero password.
2. **[SISTEMA]** Il sistema mostra la form per l'inserimento della matricola.
3. **[ACT-AMMINISTRATORE]** L'amministratore inserisce la propria matricola e preme il tasto di conferma.
4. **[SISTEMA]** Il sistema verifica i dati e invia la password all'indirizzo email dell'amministratore.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-138`, `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-020.A01` → `UC-EA-138`: Nel caso in cui l’amministratore inserisce una matricola non presente nel sistema, il sistema chiama il caso d’uso DatiErrati
  - `UC-EA-020.A02` → `UC-EA-139`: Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- Il sistema invia la password
- Nel caso in cui l’amministratore inserisce una matricola non presente nel sistema, il sistema chiama il caso d’uso DatiErrati
- Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti
