# UC-EA-063 — InformazioniConsultorioGiovani

- **ID artefatto:** `EA63`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA63.txt` (`sha256: 2abf10fafbe1...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_063(UC-EA-063<br/>InformazioniConsultorioGiovani)
    UC_EA_069(UC-EA-069)
    UC_EA_071(UC-EA-071)
  end
  ACT_CITTADINO --> UC_EA_063
  UC_EA_063 -.->|include| UC_EA_069
  UC_EA_063 -.->|include| UC_EA_071
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il cittadino ha effettuato l'accesso al sistema.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino richiede la visualizzazione dell'elenco dei consultori.
2. **[SISTEMA]** Il sistema permette di visualizzare l'elenco dei consultori.
3. **[ACT-CITTADINO]** Il cittadino sceglie il consultorio.
4. **[SISTEMA]** Il sistema restituisce le informazioni riguardanti il consultorio prescelto visualizzandone dati come: • la localizzazione; • le date e gli orari d'apertura. • l'eventuale lista dei colloqui prenotati (invocando il caso d'uso VisualizzazionePrenotazioneConsultorio).

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-069`, `UC-EA-071`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-063.A01` → `UC-EA-069`: Nel caso in cui il cittadino voglia prenotare un colloquio il sistema chiama il caso d'uso, PrenotazioneColloquio.

## Postcondizioni

- Il cittadino ha visionato le informazioni su consultorio
- Nel caso in cui il cittadino voglia prenotare un colloquio il sistema chiama il caso d'uso, PrenotazioneColloquio.

## Requisiti di qualità

- Non previsti

## Note di normalizzazione

- override manuale: EA63.json
