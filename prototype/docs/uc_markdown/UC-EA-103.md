# UC-EA-103 — DownloadModulo

- **ID artefatto:** `EA103`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA103.txt` (`sha256: c9d9365b2aeb...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_103(UC-EA-103<br/>DownloadModulo)
    UC_EA_100(UC-EA-100)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_103
  UC_EA_103 -.->|include| UC_EA_100
  UC_EA_103 -.->|extend| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il Cittadino è autenticato nel sistema comunale
- Il Cittadino ha avuto accesso al sistema comunale.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino accede al download della modulistica in quanto vuole entrare a far parte del Volontariato
2. **[SISTEMA]** Il sistema risponde a tale esigenza con la possibilità di visionare il modulo
3. **[ACT-CITTADINO]** Il Cittadino prende atto del modulo, e decide di avviare il download del file.
4. **[SISTEMA]** Il sistema risponde all'esigenza del Cittadino con il salvataggio del modulo per partecipare all'azione del volontariato.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-100`
- **Estende:** `UC-EA-139`
- **Alternative:**
  - `UC-EA-103.A01` → `UC-EA-100`: Il Cittadino ha effettuato correttamente il download del modulo con la concessione da parte del sistema, e pertanto verrà richiamato il caso d'uso ComeDiventareVolontari
  - `UC-EA-103.A02` → `UC-EA-139`: Il Cittadino non riesce a visualizzare la pagina relativa al download del modulo e verrà esteso il caso d'uso ServizioNonDisponibile, che gestisce I casi di failure tecniche.

## Postcondizioni

- Il Cittadino ha effettuato correttamente il download del modulo con la concessione da parte del sistema, e pertanto verrà richiamato il caso d'uso ComeDiventareVolontari
- Il Cittadino non riesce a visualizzare la pagina relativa al download del modulo e verrà esteso il caso d'uso ServizioNonDisponibile, che gestisce I casi di failure tecniche.

## Requisiti di qualità

- `QR-01` `[performance]`: Il tempo di risposta del sistema varia dai 2 ai 4 secondi per caricare il modulo se il Cittadino riesce a visualizzarlo correttamente.
- `QR-02` `[performance]`: I tempi di risposta aumentano, nell'ordine dei secondi, se il Cittadino non visualizza correttamente ciò che ha richiesto.

## Note di normalizzazione

- override manuale: EA103.json
