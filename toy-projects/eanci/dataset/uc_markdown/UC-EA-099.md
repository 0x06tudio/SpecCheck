# UC-EA-099 — CheTempoFa

- **ID artefatto:** `EA99`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA99.txt` (`sha256: 685f6bec52fd...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_099(UC-EA-099<br/>CheTempoFa)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_099
  UC_EA_099 -.->|extend| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il Cittadino è autenticato nel sistema comunale
- Il Cittadino ha avuto accesso al sistema comunale.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino accede a questa schermata per visualizzare la situazione meteorologica del comune in cui risiede.
2. **[SISTEMA]** Il sistema risponde all'esigenza del Cittadino permettendogli di visualizzare, oltre alla situazione tempo, del suo comune,anche quella delle provincie della regione a cui appartiene, con data di aggiornamento, temperature minime e massime, e ovviamente, condizioni atmosferiche espresse con una piccola immagine descrittiva.

## Relazioni e Flussi alternativi

- **Include:** nessuna
- **Estende:** `UC-EA-139`
- **Alternative:**
  - `UC-EA-099.A01` → `UC-EA-139`: Il Cittadino non riesce a visualizzare la pagina relativa alle condizioni atmosferiche del comune, pertanto, si estende il caso d'uso ServizioNonDisponibile che gestisce i casi eccezionali di failure tecniche.

## Postcondizioni

- Il Cittadino è soddisfatto delle informazioni ricevute
- Il Cittadino non riesce a visualizzare la pagina relativa alle condizioni atmosferiche del comune, pertanto, si estende il caso d'uso ServizioNonDisponibile che gestisce i casi eccezionali di failure tecniche.

## Requisiti di qualità

- `QR-01` `[performance]`: Il sistema risponde in un tempo che varia nell'ordine dei centesimi di secondo se l'utente visualizza correttamente la schermata relativa alle condizioni meteo, OR Il tempo invece varia nell'ordine dei secondi, da un minimo di 2 ad un massimo di 6, nel momento in cui l'utente Cittadino, non riesce a conoscere le condizioni meteo comunali.
