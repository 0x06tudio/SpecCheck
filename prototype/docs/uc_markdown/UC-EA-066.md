# UC-EA-066 — IscrizioneNewsInformagiovani

- **ID artefatto:** `EA66`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA66.txt` (`sha256: 0bd4d51b32d7...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_066(UC-EA-066<br/>IscrizioneNewsInformagiovani)
    UC_EA_139(UC-EA-139)
    UC_EA_068(UC-EA-068)
  end
  ACT_CITTADINO --> UC_EA_066
  UC_EA_066 -.->|include| UC_EA_139
  UC_EA_066 -.->|include| UC_EA_068
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Questo caso richiede che il cittadino ha effettuato la procedura di autenticazione.

## Flusso principale

1. **[ACT-CITTADINO]** Il cittadino richiede l'iscrizione alle news di informagiovani per ricevere advertise relative al servizio.
2. **[SISTEMA]** Il sistema visualizza un form per la sottomissione della richiesta.
3. **[ACT-CITTADINO]** Il cittadino inserisce i dati della richiesta di news in un form.
4. **[SISTEMA]** Il sistema riceve il form, verifica i dati e sottomette la richiesta.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-139`, `UC-EA-068`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-066.A01` → `UC-EA-139`: Qualora si verificasse un errore nella fase di richiesta delle news, il sistema chiama il caso d'uso ServizioNonDisponibile
  - `UC-EA-066.A02` → `UC-EA-068`: Qualora il cittadino decidesse di annullare la richiesta delle news, il sistema chiama il caso d'uso NewsAnnullato.

## Postcondizioni

- Il sistema ha sottomesso la richiesta del richiedente
- Qualora si verificasse un errore nella fase di richiesta delle news, il sistema chiama il caso d'uso ServizioNonDisponibile
- Qualora il cittadino decidesse di annullare la richiesta delle news, il sistema chiama il caso d'uso NewsAnnullato.

## Requisiti di qualità

- Non previsti
