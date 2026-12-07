# UC-EA-060 — CancellazioneCardGiovani

- **ID artefatto:** `EA60`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA60.txt` (`sha256: 0f19fba62398...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_060(UC-EA-060<br/>CancellazioneCardGiovani)
    UC_EA_138(UC-EA-138)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_060
  UC_EA_060 -.->|include| UC_EA_138
  UC_EA_060 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Questo caso richiede che il cittadino ha effettuato la procedura di autenticazione e che abbia una CardGiovani.

## Flusso principale

1. **[ACT-CITTADINO]** Il cittadino richiede la cancellazione della CardGiovani.
2. **[SISTEMA]** Il sistema visualizza un form per l'inserimento del numero della Card.
3. **[ACT-CITTADINO]** Il cittadino inserisce il numero.
4. **[SISTEMA]** Il sistema verifica l'esistenza della card e l'appartenenza al cittadino.
5. **[SISTEMA]** Il sistema visualizza un form per la conferma della richiesta.
6. **[ACT-CITTADINO]** Il cittadino conferma l'eliminazione della card.
7. **[SISTEMA]** Il sistema elimina la card giovani dal repository.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-138`, `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-060.A01` → `UC-EA-138`: Nel caso in cui il cittadino abbia inserito il numero di una card inesistente o non di sua proprietà il sistema chiama il caso d'uso DatiErrati.
  - `UC-EA-060.A02` → `UC-EA-139`: Qualora si verificasse una failure nella richiesta il sistema chiama il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- Il sistema ha effettuato la cancellazione della card.
- Nel caso in cui il cittadino abbia inserito il numero di una card inesistente o non di sua proprietà il sistema chiama il caso d'uso DatiErrati.
- Qualora si verificasse una failure nella richiesta il sistema chiama il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti
