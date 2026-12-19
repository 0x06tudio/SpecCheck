# UC-EA-109 — ProtezioneCivile

- **ID artefatto:** `EA109`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA109.txt` (`sha256: 7455179df269...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_109(UC-EA-109<br/>ProtezioneCivile)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_109
  UC_EA_109 -.->|extend| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il Cittadino è autenticato nel sistema
- Il Cittadino ha avuto accesso al sistema comunale.

## Flusso principale

1. **[ACT-CITTADINO]** Il cittadino accede alla scheda descrittiva circa le informazioni di carattere generale riguardo l'organo comunale in questione.
2. **[SISTEMA]** Il sistema risponde alla funzionalità informativa, permettendo la visualizzazione di una descrizione circa i ruoli attivi svolti dalla Protezione Civile.

## Relazioni e Flussi alternativi

- **Include:** nessuna
- **Estende:** `UC-EA-139`
- **Alternative:**
  - `UC-EA-109.A01` → `UC-EA-139`: Nel caso in cui il sistema non riesca a far visualizzare la scheda, viene esteso il caso d'uso ServizioNonDisponibile che gestisce I casi di failure tecniche.

## Postcondizioni

- Il sistema mette a disposizione del Cittadino la scheda descrittiva ed egli ne prende atto
- Nel caso in cui il sistema non riesca a far visualizzare la scheda, viene esteso il caso d'uso ServizioNonDisponibile che gestisce I casi di failure tecniche.

## Requisiti di qualità

- `QR-01` `[performance]`: Il tempo di risposta all'esigenza del cittadino è nell'ordine dei centesimi di secondo se il Cittadino visualizza correttamente la schermata.
- `QR-02` `[performance]`: I tempi di risposta variano nell'ordine dei secondi, da un minimo di 3 ad un massimo di 7, se il Cittadino non visualizza correttamente la schermata descrittiva.
