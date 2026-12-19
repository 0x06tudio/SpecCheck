# UC-EA-093 — AggiornaAnalisiAmbientali

- **ID artefatto:** `EA93`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA93.txt` (`sha256: 043897b438ad...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_IMPIEGATO([ACT-IMPIEGATO])
  subgraph SYS["eANCI"]
    UC_EA_093(UC-EA-093<br/>AggiornaAnalisiAmbientali)
    UC_EA_139(UC-EA-139)
  end
  ACT_IMPIEGATO --> UC_EA_093
  UC_EA_093 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-IMPIEGATO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- L'impiegato si è autenticato nel sistema.

## Flusso principale

1. **[ACT-IMPIEGATO]** L'impiegato comunale dopo essersi autenticato nel sistema aggiorna il form che prevede semplicemente la copia del referto delle analisi effettuate sull'ambiente dalla Protezione Civile
2. **[SISTEMA]** Il sistema risponde mettendo a disposizione dell'impiegato un form in cui riportare le informazioni redatte dagli esperti chimici.
3. **[ACT-IMPIEGATO]** L'impiegato completa il campo del form presentato dal sistema e lo sottomette.
4. **[SISTEMA]** Il sistema ne aggiorna il form e permette la visualizzazione di quest'ultimo al Cittadino.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-093.A01` → `UC-EA-139`: L'impiegato non può completare l'aggiornamento e pertanto viene richiamato il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- La sottomissione è andata a buon fine
- L'impiegato non può completare l'aggiornamento e pertanto viene richiamato il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti

## Note di normalizzazione

- override manuale: EA93.json
