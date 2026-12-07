# UC-EA-074 — InformazioniEventiNelTerritorio

- **ID artefatto:** `EA74`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA74.txt` (`sha256: 412a2c3160d0...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_074(UC-EA-074<br/>InformazioniEventiNelTerritorio)
  end
  ACT_CITTADINO --> UC_EA_074
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il cittadino ha effettuato l'accesso al sistema.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino richiede la visualizzazione dell'elenco degli eventi.
2. **[SISTEMA]** Il sistema permette di visualizzare l'elenco degli eventi.
3. **[ACT-CITTADINO]** Il cittadino sceglie l'evento.
4. **[SISTEMA]** Il sistema restituisce le informazioni riguardanti l'evento prescelto visualizzandone dati come: il luogo; la data e l'ora dell'evento; sito che gestisce l'evento (Pro-loco).

## Relazioni e Flussi alternativi

- **Include:** nessuna
- **Estende:** nessuna
- **Alternative:** nessuna

## Postcondizioni

- Il cittadino ha visionato le informazioni sull'evento
- Nel caso in cui il cittadino voglia prenotare l'evento verrà rimandato al sito dell'evento.

## Requisiti di qualità

- Non previsti

## Note di normalizzazione

- override manuale: EA74.json
