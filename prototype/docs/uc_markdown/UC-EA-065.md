# UC-EA-065 — IscrizioneCardGiovani

- **ID artefatto:** `EA65`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA65.txt` (`sha256: e9ad9ba0d613...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_065(UC-EA-065<br/>IscrizioneCardGiovani)
    UC_EA_139(UC-EA-139)
    UC_EA_138(UC-EA-138)
    UC_EA_061(UC-EA-061)
  end
  ACT_CITTADINO --> UC_EA_065
  UC_EA_065 -.->|include| UC_EA_139
  UC_EA_065 -.->|include| UC_EA_138
  UC_EA_065 -.->|include| UC_EA_061
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Questo caso richiede che il cittadino ha effettuato la procedura di autenticazione.

## Flusso principale

1. **[ACT-CITTADINO]** Il cittadino richiede l'iscrizione alla card giovani.
2. **[SISTEMA]** Il sistema visualizza un form per la sottomissione della richiesta.
3. **[ACT-CITTADINO]** Il cittadino inserisce i dati della richiesta della card in un form.
4. **[SISTEMA]** Il sistema riceve il form, verifica i dati e sottomette la richiesta.
5. **[SISTEMA]** Il sistema comunica l'avvenuto inserimento della card e visualizza in un form il numero della card e il riepilogo dei dati inseriti.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-139`, `UC-EA-138`, `UC-EA-061`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-065.A01` → `UC-EA-139`: Qualora si verificasse un errore nella fase di richiesta della card, il sistema chiama il caso d'uso ServizioNonDisponibile
  - `UC-EA-065.A02` → `UC-EA-138`: Nel caso in cui il cittadino inserisca dei dati incorretti il sistema chiama il caso d'uso DatiErrati
  - `UC-EA-065.A03` → `UC-EA-061`: Qualora il cittadino decidesse di annullare la richiesta della card, il sistema chiama il caso d'uso CardAnnullata.

## Postcondizioni

- Il sistema ha visualizzato il form di riepilogo
- Qualora si verificasse un errore nella fase di richiesta della card, il sistema chiama il caso d'uso ServizioNonDisponibile
- Nel caso in cui il cittadino inserisca dei dati incorretti il sistema chiama il caso d'uso DatiErrati
- Qualora il cittadino decidesse di annullare la richiesta della card, il sistema chiama il caso d'uso CardAnnullata.

## Requisiti di qualità

- Non previsti
