# UC-EA-102 — DownloadIscrizione

- **ID artefatto:** `EA102`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA102.txt` (`sha256: 16f5d1b0994e...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_102(UC-EA-102<br/>DownloadIscrizione)
    UC_EA_113(UC-EA-113)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_102
  UC_EA_102 -.->|include| UC_EA_113
  UC_EA_102 -.->|extend| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il Cittadino si è autenticato nel sistema
- Il Cittadino ha avuto accesso al sistema comunale.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino accede a questa schermata perché vuole iscriversi al Servizio Civile.
2. **[SISTEMA]** Il sistema risponde con una pagina dove il Cittadino che ne ha fatto richiesta, può effettuare il download del modulo da compilare e presentare alla sede della Protezione Civile.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-113`
- **Estende:** `UC-EA-139`
- **Alternative:**
  - `UC-EA-102.A01` → `UC-EA-113`: Il Cittadino ha completato il download del modulo che deve compilare e consegnare personalmente in quanto richiede l'accompagnamento di moduli esterni, e viene richiamato il caso d'uso ServizioCivile.
  - `UC-EA-102.A02` → `UC-EA-139`: Il Cittadino non riesce a visualizzare il download del modulo, e pertanto si estende il caso d'uso ServizioNonDisponibile, che gestisce i casi di failure tecniche.

## Postcondizioni

- Il Cittadino ha completato il download del modulo che deve compilare e consegnare personalmente in quanto richiede l'accompagnamento di moduli esterni, e viene richiamato il caso d'uso ServizioCivile.
- Il Cittadino non riesce a visualizzare il download del modulo, e pertanto si estende il caso d'uso ServizioNonDisponibile, che gestisce i casi di failure tecniche.

## Requisiti di qualità

- `QR-01` `[performance]`: Il tempo di risposta del sistema per caricare il download del modulo varia dai 2 a 4 secondi, OR Il tempo di risposta del sistema varia dai 5 a 7 secondi se il download del modulo non va a buon fine.
