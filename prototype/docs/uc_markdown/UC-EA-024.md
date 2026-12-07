# UC-EA-024 — RicercaImpiegato

- **ID artefatto:** `EA24`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA24.txt` (`sha256: 16c1eb6af75c...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_AMMINISTRATORE([ACT-AMMINISTRATORE])
  subgraph SYS["eANCI"]
    UC_EA_024(UC-EA-024<br/>RicercaImpiegato)
    UC_EA_138(UC-EA-138)
    UC_EA_005(UC-EA-005)
    UC_EA_015(UC-EA-015)
    UC_EA_139(UC-EA-139)
  end
  ACT_AMMINISTRATORE --> UC_EA_024
  UC_EA_024 -.->|include| UC_EA_138
  UC_EA_024 -.->|include| UC_EA_005
  UC_EA_024 -.->|include| UC_EA_015
  UC_EA_024 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-AMMINISTRATORE`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- L'amministratore si è autenticato nel sistema.

## Flusso principale

1. **[ACT-AMMINISTRATORE]** L'amministratore preme sul bottone Ricerca impiegato.
2. **[SISTEMA]** Il sistema mostra il form per la ricerca di un impiegato.
3. **[ACT-AMMINISTRATORE]** L'amministratore effettua una ricerca tramite i dati del impiegato.
4. **[SISTEMA]** Il sistema restituisce i dati del impiegato ricercato.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-138`, `UC-EA-005`, `UC-EA-015`, `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-024.A01` → `UC-EA-138`: Nel caso in cui l'impiegato non è trovato il sistema richiama il caso d'uso DatiErrati
  - `UC-EA-024.A02` → `UC-EA-005`: Nel caso in cui l'amministratore vuole cancellare un impiegato , il sistema chiama il caso d’uso CancellaImpiegato
  - `UC-EA-024.A03` → `UC-EA-015`: Nel caso in cui l'amministratore vuole modificare un impiegato , il sistema chiama il caso d’uso ModificaImpiegato
  - `UC-EA-024.A04` → `UC-EA-139`: Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- Il sistema visualizza la schermata del impiegato
- Nel caso in cui l'impiegato non è trovato il sistema richiama il caso d'uso DatiErrati
- Nel caso in cui l'amministratore vuole cancellare un impiegato , il sistema chiama il caso d’uso CancellaImpiegato
- Nel caso in cui l'amministratore vuole modificare un impiegato , il sistema chiama il caso d’uso ModificaImpiegato
- Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- `QR-01` `[existence, length]`: La stringa matricola è presente nel sistema, contiene solo caratteri numerici ed ha una lunghezza di 6 caratteri.

## Note di normalizzazione

- relazione risolta da mappa manuale: CancellaImpiegato
- override manuale: EA24.json
