# UC-EA-079 — VisualizzaInformazioni

- **ID artefatto:** `EA79`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA79.txt` (`sha256: c21cbd8ad8ee...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_079(UC-EA-079<br/>VisualizzaInformazioni)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_079
  UC_EA_079 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Questo caso richiede che il cittadino ha effettuato l'accesso al sistema.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino richiede la visualizzazione della informazioni presenti sul territorio.
2. **[SISTEMA]** Il sistema restituisce le informazioni riguardanti il territorio visualizzandone dati come: • biblioteche; • eventi; • musei; • promozioni presenti sul territorio.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-079.A01` → `UC-EA-139`: Nel caso in cui il sistema non sia disponibile richiama il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- Il Cittadino ha visionato le informazioni
- Nel caso in cui il sistema non sia disponibile richiama il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti
