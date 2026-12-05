# UC-EA-062 — EliminazionePrenotazioneColloquio

- **ID artefatto:** `EA62`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA62.txt` (`sha256: 456243ccd088...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_062(UC-EA-062<br/>EliminazionePrenotazioneColloquio)
    UC_EA_071(UC-EA-071)
  end
  ACT_CITTADINO --> UC_EA_062
  UC_EA_062 -.->|extend| UC_EA_071
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Questo estende il caso d'uso VisualizzazionePrenotazioneConsultor io considerando il caso in cui il cittadino voglia eliminare la prenotazione scelta.

## Flusso principale

1. **[ACT-CITTADINO]** Il cittadino richiede la cancellazione della prenotazione del colloquio nel consultorio.
2. **[SISTEMA]** Il sistema visualizza un form per la conferma della richiesta.
3. **[ACT-CITTADINO]** Il cittadino conferma l'eliminazione della prenotazione.
4. **[SISTEMA]** Ilsistemaeliminalaprenotazione.

## Relazioni e Flussi alternativi

- **Include:** nessuna
- **Estende:** `UC-EA-071`
- **Alternative:** nessuna

## Postcondizioni

- Il sistema ha effettuato la cancellazione della prenotazione.

## Requisiti di qualità

- Non previsti

## Note di normalizzazione

- relazione risolta per prefisso: VisualizzazionePrenotazioneConsultor -> VisualizzazionePrenotazioneConsultorio
