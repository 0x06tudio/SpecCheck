# UC-EA-027 — CambioStatoDiFamiglia

- **ID artefatto:** `EA27`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA27.txt` (`sha256: 0f90e107c9e9...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  ACT_IMPIEGATO([ACT-IMPIEGATO])
  subgraph SYS["eANCI"]
    UC_EA_027(UC-EA-027<br/>CambioStatoDiFamiglia)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_027
  ACT_IMPIEGATO --> UC_EA_027
  UC_EA_027 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** `ACT-IMPIEGATO`
- **Sistema:** `eANCI`

## Precondizioni

- Il Cittadino si è autenticato nel sistema.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino preme sul bottone Cambio stato di famiglia.
2. **[SISTEMA]** Il sistema mostra al cittadino il form da compilare.
3. **[ACT-CITTADINO]** Il cittadino inserisce i dati del nuovo nucleo familiare e invia la richiesta.
4. **[SISTEMA]** Il sistema invia la richiesta all'impiegato competente.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-027.A01` → `UC-EA-139`: Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- Il Sistema crea il documento da consegnare all'ufficio competente.
- Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti

## Note di normalizzazione

- override manuale: EA27.json
