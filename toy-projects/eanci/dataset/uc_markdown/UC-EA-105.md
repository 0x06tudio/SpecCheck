# UC-EA-105 — Incendi

- **ID artefatto:** `EA105`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA105.txt` (`sha256: 31310d96959a...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_105(UC-EA-105<br/>Incendi)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_105
  UC_EA_105 -.->|extend| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il Cittadino è autenticato nel sistema comunale
- Il Cittadino ha avuto accesso al sistema comunale.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino può accedere a questa sezione se ha scelto di visionare il caso d'uso Rischi, e decida di saperne di più circa le possibili cause che scatenano gli incendi.
2. **[SISTEMA]** Il sistema risponde all'esigenza del Cittadino con una descrizione dettagliata su come prevenire gli incendi, e chi si occupa di essi.

## Relazioni e Flussi alternativi

- **Include:** nessuna
- **Estende:** `UC-EA-139`
- **Alternative:**
  - `UC-EA-105.A01` → `UC-EA-139`: Il Cittadino non riesce a visualizzare la scheda descrittiva della funzionalità Incendi , mentre verrà esteso il caso d'uso ServizioNonDisponibile, che gestisce i casi di failure tecniche.

## Postcondizioni

- Il Cittadino è soddisfatto delle informazioni che gli sono state fornite
- Il Cittadino non riesce a visualizzare la scheda descrittiva della funzionalità Incendi , mentre verrà esteso il caso d'uso ServizioNonDisponibile, che gestisce i casi di failure tecniche.

## Requisiti di qualità

- `QR-01` `[performance]`: Il tempo di risposta è nell'ordine dei centesimi di secondo se la pagina viene correttamente visualizzata dal richiedente del servizio.
- `QR-02` `[performance]`: In caso il Cittadino non riuscisse a visualizzare la scheda descrittiva per questa funzionalità, il sistema impiegherebbe qualche secondo per richiamare il caso d'uso che gestisce l'eccezione.
