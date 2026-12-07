# UC-EA-067 — ModificaPrenotazioneColloquio

- **ID artefatto:** `EA67`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA67.txt` (`sha256: 4f3050c9f74b...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_067(UC-EA-067<br/>ModificaPrenotazioneColloquio)
    UC_EA_071(UC-EA-071)
  end
  ACT_CITTADINO --> UC_EA_067
  UC_EA_067 -.->|extend| UC_EA_071
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Questo estende il caso d'uso VisualizzazionePrenotazioneConsultor io considerando il caso in cui il cittadino voglia modificare la prenotazione scelta.

## Flusso principale

1. **[ACT-CITTADINO]** Il cittadino richiede la modifica della prenotazione del colloquio nel consultorio.
2. **[SISTEMA]** Il sistema visualizza un form per la modifica dei campi della prenotazione.
3. **[ACT-CITTADINO]** Il cittadino effettua le modifiche nel form conferma la prenotazione.
4. **[SISTEMA]** Ilsistemamodificalaprenotazione.

## Relazioni e Flussi alternativi

- **Include:** nessuna
- **Estende:** `UC-EA-071`
- **Alternative:** nessuna

## Postcondizioni

- Il sistema ha effettuato la modifica della prenotazione.

## Requisiti di qualità

- Non previsti

## Note di normalizzazione

- relazione risolta per prefisso: VisualizzazionePrenotazioneConsultor -> VisualizzazionePrenotazioneConsultorio
