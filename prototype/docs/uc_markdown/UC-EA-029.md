# UC-EA-029 — ModificaPratica

- **ID artefatto:** `EA29`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA29.txt` (`sha256: c4d445d9bb4a...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_029(UC-EA-029<br/>ModificaPratica)
    UC_EA_139(UC-EA-139)
    UC_EA_041(UC-EA-041)
  end
  ACT_CITTADINO --> UC_EA_029
  UC_EA_029 -.->|include| UC_EA_139
  UC_EA_029 -.->|extend| UC_EA_041
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il cittadino si è autenticato nel sistema. Questo caso d’uso estende VisualizzaPratica e si verifica quando il cittadino vuole modificare la pratica.

## Flusso principale

1. **[ACT-CITTADINO]** Il cittadino preme il pulsante di modifica pratica (Carta d'identità, Cambio Residenza) se la pratica non è stata inizializzata.
2. **[SISTEMA]** Il sistema mostra un form per la modifica della pratica.
3. **[ACT-CITTADINO]** Il cittadino inserisce i dati.
4. **[SISTEMA]** Il sistema salva le modifiche apportate.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-139`
- **Estende:** `UC-EA-041`
- **Alternative:**
  - `UC-EA-029.A01` → `UC-EA-139`: Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- Il sistema modifica la pratica
- Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti

## Note di normalizzazione

- relazione risolta da mappa manuale: VisualizzaPratica
- override manuale: EA29.json
