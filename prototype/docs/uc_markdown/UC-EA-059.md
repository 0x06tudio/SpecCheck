# UC-EA-059 — CancellaIscrizioneNewsInformagiovani

- **ID artefatto:** `EA59`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA59.txt` (`sha256: 2bbfd8c5ff66...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_059(UC-EA-059<br/>CancellaIscrizioneNewsInformagiovani)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_059
  UC_EA_059 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Questo caso richiede che il cittadino ha effettuato la procedura di autenticazione.

## Flusso principale

1. **[ACT-CITTADINO]** Il cittadino richiede la cancellazione dal servizio di advertise relativo alle news di informagiovani.
2. **[SISTEMA]** Il sistema visualizza un form per la conferma della richiesta.
3. **[ACT-CITTADINO]** Il cittadino conferma l'operazione di cancellazione inscrizione.
4. **[SISTEMA]** Il sistema elimina il cittadino dal servizio di advertise.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-059.A01` → `UC-EA-139`: Qualora si verificasse un errore nella fase di eliminazione dal servizio delle news, il sistema chiama il caso d'uso ServizioNonDisponibile

## Postcondizioni

- Il sistema ha eseguito la richiesta del cittadino
- Qualora si verificasse un errore nella fase di eliminazione dal servizio delle news, il sistema chiama il caso d'uso ServizioNonDisponibile

## Requisiti di qualità

- Non previsti
