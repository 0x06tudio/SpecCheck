# UC-EA-071 — VisualizzazionePrenotazioneConsultorio

- **ID artefatto:** `EA71`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA71.txt` (`sha256: 4d34668c7734...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_071(UC-EA-071<br/>VisualizzazionePrenotazioneConsultorio)
    UC_EA_067(UC-EA-067)
  end
  ACT_CITTADINO --> UC_EA_071
  UC_EA_071 -.->|include| UC_EA_067
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Questo caso richiede che il cittadino ha effettuato la procedura di autenticazione.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino richiede la visualizzazione della prenotazione effettuata in un consultorio.
2. **[SISTEMA]** Il sistema restituisce le informazioni riguardanti la prenotazione prescelta visualizzandone dati come: • Data e ora; • Consultorio.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-067`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-071.A01` → `UC-EA-067`: Nel caso in cui il cittadino voglia modificare/cancellare una prenotazione, il sistema chiama il caso d'uso, ModificaPrenotazioneColloquio/Elimi nazionePrenotazioneColloquio .

## Postcondizioni

- Il Cittadino ha visionato le informazioni sulla prenotazione
- Nel caso in cui il cittadino voglia modificare/cancellare una prenotazione, il sistema chiama il caso d'uso, ModificaPrenotazioneColloquio/Elimi nazionePrenotazioneColloquio .

## Requisiti di qualità

- Non previsti
