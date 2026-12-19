# UC-EA-075 — InformazioniMusei

- **ID artefatto:** `EA75`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA75.txt` (`sha256: 86c65fde39dd...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_075(UC-EA-075<br/>InformazioniMusei)
  end
  ACT_CITTADINO --> UC_EA_075
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il cittadino ha effettuato l'accesso al sistema.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino richiede la visualizzazione dell'elenco dei musei.
2. **[SISTEMA]** Il sistema permette di visualizzare l'elenco dei musei.
3. **[ACT-CITTADINO]** Il cittadino sceglie il museo.
4. **[SISTEMA]** Il sistema restituisce le informazioni riguardanti il museo prescelto visualizzandone dati come: la localizzazione; le date e gli orari d'apertura; il link al sito del museo.

## Relazioni e Flussi alternativi

- **Include:** nessuna
- **Estende:** nessuna
- **Alternative:** nessuna

## Postcondizioni

- Il cittadino ha visionato le informazioni sul museo
- Nel caso in cui il cittadino voglia prenotare la visita verrà rimandato al sito del museo.

## Requisiti di qualità

- Non previsti

## Note di normalizzazione

- override manuale: EA75.json
