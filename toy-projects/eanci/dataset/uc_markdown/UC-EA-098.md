# UC-EA-098 — Boschi

- **ID artefatto:** `EA98`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA98.txt` (`sha256: 5a1af7a157d0...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_098(UC-EA-098<br/>Boschi)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_098
  UC_EA_098 -.->|extend| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il Cittadino è autenticato all'interno del sistema comunale
- Il Cittadino ha avuto accesso al sistema comunale.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino accede a questa schermata per poter conoscere i consigli che la Protezione Civile mette a disposizione di chiunque al fine di evitare e far evitare gli incendi boschivi.
2. **[SISTEMA]** Il sistema mette a disposizione una schermata con una serie di regola che il Cittadino dovrebbe seguire e far seguire se si trova con terze parti, per impedire il verificarsi di incendi dolosi, e in caso di questo, quale autorità chiamare.

## Relazioni e Flussi alternativi

- **Include:** nessuna
- **Estende:** `UC-EA-139`
- **Alternative:**
  - `UC-EA-098.A01` → `UC-EA-139`: Il Cittadino non riesce a visualizzare la schermata descrittiva, pertanto viene esteso il caso d'uso ServizioNonDisponibile che gestisce i casi di failure tecniche.

## Postcondizioni

- Il Cittadino è soddisfatto delle informazioni e dei consigli ricevuti
- Il Cittadino non riesce a visualizzare la schermata descrittiva, pertanto viene esteso il caso d'uso ServizioNonDisponibile che gestisce i casi di failure tecniche.

## Requisiti di qualità

- `QR-01` `[performance]`: Il sistema impiega tempo nell'ordine dei centesimi di secondo per far visualizzare la schermata a chi la richiede, OR Il sistema impiegherebbe invece, tempo nell'ordine di 3-5 secondi, se la schermata non viene visualizzata correttamente.
