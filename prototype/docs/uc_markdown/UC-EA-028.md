# UC-EA-028 — CancellaPratica

- **ID artefatto:** `EA28`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA28.txt` (`sha256: cea09a8cdd3a...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_028(UC-EA-028<br/>CancellaPratica)
    UC_EA_139(UC-EA-139)
    UC_EA_041(UC-EA-041)
  end
  ACT_CITTADINO --> UC_EA_028
  UC_EA_028 -.->|include| UC_EA_139
  UC_EA_028 -.->|extend| UC_EA_041
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il cittadino si è autenticato nel sistema.
- Questo caso d'uso estende VisualizzaPratica e si verifica quando il cittadino vuole cancellare la pratica.

## Flusso principale

1. **[ACT-CITTADINO]** Il cittadino preme il pulsante di cancellazione pratica (Carta d'identità, Cambio Residenza) se la pratica non è stata inizializzata.
2. **[SISTEMA]** Il sistema chiede al cittadino una conferma.
3. **[ACT-CITTADINO]** Il cittadino conferma l'operazione.
4. **[SISTEMA]** Il sistema cancella la pratica.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-139`
- **Estende:** `UC-EA-041`
- **Alternative:**
  - `UC-EA-028.A01` → `UC-EA-139`: Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- Il cittadino non conferma l'operazione.
- Il sistema cancella la pratica.
- Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti

## Note di normalizzazione

- relazione risolta da mappa manuale: VisualizzaPratica
- override manuale: EA28.json
