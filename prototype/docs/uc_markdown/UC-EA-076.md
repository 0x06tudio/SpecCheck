# UC-EA-076 — InformazioniPromozioneTerritoriale

- **ID artefatto:** `EA76`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA76.txt` (`sha256: 5dde08acfb23...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_076(UC-EA-076<br/>InformazioniPromozioneTerritoriale)
  end
  ACT_CITTADINO --> UC_EA_076
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il cittadino ha effettuato l'accesso al sistema.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino richiede la visualizzazione dell'elenco delle promozioni territoriali.
2. **[SISTEMA]** Il sistema permette di visualizzare l'elenco delle promozioni.
3. **[ACT-CITTADINO]** Il cittadino sceglie la promozione.
4. **[SISTEMA]** Il sistema restituisce le informazioni riguardanti la promozione prescelta.

## Relazioni e Flussi alternativi

- **Include:** nessuna
- **Estende:** nessuna
- **Alternative:** nessuna

## Postcondizioni

- Il cittadino ha visionato le informazioni sulla promozione territoriale
- Nel caso in cui il cittadino voglia visionare una promozione territoriale verrà rimandato al sito dell'ente turismo.

## Requisiti di qualità

- Non previsti

## Note di normalizzazione

- override manuale: EA76.json
