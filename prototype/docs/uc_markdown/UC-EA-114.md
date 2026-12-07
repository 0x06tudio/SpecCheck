# UC-EA-114 — Sismico

- **ID artefatto:** `EA114`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA114.txt` (`sha256: e8395ba13718...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_114(UC-EA-114<br/>Sismico)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_114
  UC_EA_114 -.->|extend| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il Cittadino è autenticato nel sistema comunale
- Il Cittadino ha avuto accesso al sistema comunale.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino accede alla schermata descrittiva di come avviene il monitoraggio sismico del territorio e la possibilità di acquisire informazioni circa le cause di un terremoto, e le tecnologie di misurazione e prevenzione utilizzate dagli specialisti del nucleo operativo.
2. **[SISTEMA]** Il sistema risponde fornendo al Cittadino la possibilità di visionare in modo sempre descrittivo, le caratteristiche degli strumenti, il lavoro svolto dagli specialisti, e gli enti nazionali con cui essi collaborano.

## Relazioni e Flussi alternativi

- **Include:** nessuna
- **Estende:** `UC-EA-139`
- **Alternative:**
  - `UC-EA-114.A01` → `UC-EA-139`: Il Cittadino non riesce ad ottenere la schermata descrittiva, e perciò si estende il caso d'uso SerivizioNonDisponibile, che gestisce i casi di failure tecniche.

## Postcondizioni

- Il Cittadino è soddisfatto delle informazioni reperite, messe a disposizione dalla Protezione Civile
- Il Cittadino non riesce ad ottenere la schermata descrittiva, e perciò si estende il caso d'uso SerivizioNonDisponibile, che gestisce i casi di failure tecniche.

## Requisiti di qualità

- `QR-01` `[performance]`: I tempi di reazione del sistema alla richiesta del Cittadino sono nell'ordine dei centesimi di secondo, se la visualizzazione è andata a buon fine, OR Se il Cittadino non riesce a visualizzare correttamente la scheda d'informazione, il sistema risponderà in un tempo che varia dai 4 ai 6 secondi.

## Note di normalizzazione

- relazione risolta da mappa manuale: SerivizioNonDisponibile
