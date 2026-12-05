# UC-EA-069 — PrenotazioneColloquio

- **ID artefatto:** `EA69`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA69.txt` (`sha256: 0abce49eceba...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_069(UC-EA-069<br/>PrenotazioneColloquio)
    UC_EA_139(UC-EA-139)
    UC_EA_070(UC-EA-070)
    UC_EA_063(UC-EA-063)
  end
  ACT_CITTADINO --> UC_EA_069
  UC_EA_069 -.->|include| UC_EA_139
  UC_EA_069 -.->|include| UC_EA_070
  UC_EA_069 -.->|extend| UC_EA_063
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Questo caso d'uso estende InformazioniConsultorioGiovani e interviene quando un cittadino decide di effettuare una prenotazione di un colloquio.
- Questo caso richiede che il cittadino ha effettuato la procedura di autenticazione.

## Flusso principale

1. **[ACT-CITTADINO]** Il cittadino richiede un colloquio nel consultorio preselezionato.
2. **[SISTEMA]** Il sistema visualizza un form per la sottomissione della richiesta.
3. **[ACT-CITTADINO]** Il cittadino inserisce i dati della richiesta di colloquio in un form.
4. **[SISTEMA]** Il sistema riceve il form, verifica i dati per la prenotazione e sottomette la richiesta.
5. **[ACT-CITTADINO]** Cittadino richiede stampa la ricevuta della prenotazione del colloquio.
6. **[SISTEMA]** Ilsistemastampalaprenotazione.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-139`, `UC-EA-070`
- **Estende:** `UC-EA-063`
- **Alternative:**
  - `UC-EA-069.A01` → `UC-EA-139`: Qualora si verificasse un errore nella fase di prenotazione del colloquio, il sistema chiama il caso d'uso ServizioNonDisponibile
  - `UC-EA-069.A02` → `UC-EA-070`: Qualora il cittadino decidesse di annullare la prenotazione del colloquio, il sistema chiama il caso d'uso PrenotazioneColloquioAnnullato

## Postcondizioni

- Il sistema ha prenotato il colloquio del richiedente
- Qualora si verificasse un errore nella fase di prenotazione del colloquio, il sistema chiama il caso d'uso ServizioNonDisponibile
- Qualora il cittadino decidesse di annullare la prenotazione del colloquio, il sistema chiama il caso d'uso PrenotazioneColloquioAnnullato

## Requisiti di qualità

- Non previsti
