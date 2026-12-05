# UC-EA-094 — AggiornaBandiEConcorsi

- **ID artefatto:** `EA94`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA94.txt` (`sha256: fad3af39af86...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_IMPIEGATO([ACT-IMPIEGATO])
  subgraph SYS["eANCI"]
    UC_EA_094(UC-EA-094<br/>AggiornaBandiEConcorsi)
    UC_EA_139(UC-EA-139)
  end
  ACT_IMPIEGATO --> UC_EA_094
  UC_EA_094 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-IMPIEGATO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- L'impiegato si è autenticato nel sistema.

## Flusso principale

1. **[ACT-IMPIEGATO]** L'impiegato comunale dopo essersi autenticato nel sistema aggiorna la lista delle associazioni che hanno pubblicato un nuovo bando di concorso.
2. **[SISTEMA]** Il sistema risponde mettendo a disposizione dell'impiegato un form da completare per aggiornare i campi: logo_associazione, descrizione, nome_associazione, bando.
3. **[ACT-IMPIEGATO]** L'impiegato completa i campi del form presentato dal sistema e lo sottomette.
4. **[SISTEMA]** Il sistema ne aggiorna il form e permette la visualizzazione di quest'ultimo al Cittadino.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-094.A01` → `UC-EA-139`: L'impiegato non può completare l'aggiornamento e pertanto viene richiamato il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- La sottomissione è andata a buon fine
- L'impiegato non può completare l'aggiornamento e pertanto viene richiamato il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti

## Note di normalizzazione

- override manuale: EA94.json
