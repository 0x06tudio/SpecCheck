# UC-EA-113 — ServizioCivile

- **ID artefatto:** `EA113`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA113.txt` (`sha256: debc7fccfd3f...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_113(UC-EA-113<br/>ServizioCivile)
    UC_EA_102(UC-EA-102)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_113
  UC_EA_113 -.->|include| UC_EA_102
  UC_EA_113 -.->|extend| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il Cittadino è autenticato nel sistema comunale
- Il Cittadino ha avuto accesso al sistema comunale.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino accede a questa sezione per avere informazioni circa la propria utilità a favore degli altri.
2. **[SISTEMA]** Il sistema risponde con una visualizzazione di una schermata dove chiarisce gli obiettivi del servizio civile, informazioni di carattere generale e la possibilità di chiamare il caso d'uso DownloadIscrizione.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-102`
- **Estende:** `UC-EA-139`
- **Alternative:**
  - `UC-EA-113.A01` → `UC-EA-139`: Il Cittadino non riesce a visualizzare la pagina di informazioni, e pertanto si estende il caso d'uso SerivizioNonDisponibile, che gestisce i casi di failure tecniche.

## Postcondizioni

- Il Cittadino prende atto delle informazioni ricevute
- Il Cittadino non riesce a visualizzare la pagina di informazioni, e pertanto si estende il caso d'uso SerivizioNonDisponibile, che gestisce i casi di failure tecniche.

## Requisiti di qualità

- `QR-01` `[performance]`: Il tempo di risposta è nell'ordine dei centesimi di secondo se l'utente riesce a visualizzare la pagina informativa con il relativo link al download del modulo, OR I tempi di risposta del sistema all'esigenza del Cittadino aumenta nell'ordine dei secondi se non riesce a visualizzare la scheda.

## Note di normalizzazione

- relazione risolta da mappa manuale: SerivizioNonDisponibile
