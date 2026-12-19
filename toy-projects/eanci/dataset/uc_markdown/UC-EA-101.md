# UC-EA-101 — Comitato

- **ID artefatto:** `EA101`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA101.txt` (`sha256: 30f7a1e9af95...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_101(UC-EA-101<br/>Comitato)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_101
  UC_EA_101 -.->|extend| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il Cittadino è autenticato all'interno del sistema comunale
- Il Cittadino ha avuto accesso al sistema comunale.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino accede a questo servizio per poter prendere atto della composizione gerarchica della Protezione Civile.
2. **[SISTEMA]** Il sistema risponde alla curiosità del Cittadino con una schermata dove è presente un organigramma dei componenti della Protezione Civile comunale in accordo con le altre istituzioni governative del territorio in base alla legge della Giunta Comunale da tutti approvata.

## Relazioni e Flussi alternativi

- **Include:** nessuna
- **Estende:** `UC-EA-139`
- **Alternative:**
  - `UC-EA-101.A01` → `UC-EA-139`: Se non riesce a visualizzare la pagina, si estende il caso d'uso, ServizioNonDisponibile che gestisce i casi di failure tecniche.

## Postcondizioni

- Il Cittadino prende conoscenza dei componenti dell'organo comunale
- Se non riesce a visualizzare la pagina, si estende il caso d'uso, ServizioNonDisponibile che gestisce i casi di failure tecniche.

## Requisiti di qualità

- `QR-01` `[performance]`: I tempi di risposta alla curiosità del Cittadino sono nell'ordine dei centesimi di secondo se la schermata descrittiva del caso d'uso Comitato , viene visualizzata correttamente.
- `QR-02` `[performance]`: Se la schermata non può essere fornita, il sistema risponderà in tempi che vanno nell'ordine dei 3-8 secondi.
