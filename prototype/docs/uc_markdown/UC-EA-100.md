# UC-EA-100 — ComeDiventareVolontari

- **ID artefatto:** `EA100`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA100.txt` (`sha256: 2b2e3be51f73...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_100(UC-EA-100<br/>ComeDiventareVolontari)
    UC_EA_103(UC-EA-103)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_100
  UC_EA_100 -.->|include| UC_EA_103
  UC_EA_100 -.->|extend| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il Cittadino è autenticato all'interno del sistema comunale
- Il Cittadino ha avuto accesso al sistema comunale.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino accede a questa schermata descrittiva
2. **[SISTEMA]** Il sistema risponde all'esigenza permettendogli di conoscere come fare per diventare un volontario della Protezione Civile, e dei requisiti che il Cittadino dovrà necessariamente possedere.
3. **[ACT-CITTADINO]** Il Cittadino prende atto di ciò che è scritto e desidera perciò accedere alla modulistica associata, e pertanto, verrà chiamato il caso d'uso DownloadModulo.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-103`
- **Estende:** `UC-EA-139`
- **Alternative:**
  - `UC-EA-100.A01` → `UC-EA-103`: Il Cittadino soddisfatto di ciò che ha visionato dalla pagina descrittiva e pertanto richiama il caso d'uso DownloadModulo
  - `UC-EA-100.A02` → `UC-EA-139`: Il Cittadino non riesce a visualizzare la pagina di approfondimento richiesta, mentre il sistema estende il caso d'uso ServizioNonDisponibile che gestisce i casi di failure tecniche.

## Postcondizioni

- Il Cittadino soddisfatto di ciò che ha visionato dalla pagina descrittiva e pertanto richiama il caso d'uso DownloadModulo
- Il Cittadino non riesce a visualizzare la pagina di approfondimento richiesta, mentre il sistema estende il caso d'uso ServizioNonDisponibile che gestisce i casi di failure tecniche.

## Requisiti di qualità

- `QR-01` `[performance]`: I tempi di risposta del sistema sono da ricercarsi in un range che varia nell'unità di misura dei centesimi di secondo se il Cittadino visualizza in modo corretto la scheda di approfondimento.
- `QR-02` `[performance]`: I tempi di risposta aumenta nel momento in cui il Cittadino non usufruisce del servizio di approfondimento, i cui tempi variano da un minimo di 3 ad un massimo di 6 secondi.
