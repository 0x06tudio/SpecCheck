# UC-EA-097 — BandiEConcorsi

- **ID artefatto:** `EA97`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA97.txt` (`sha256: e80b6e9a3442...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_097(UC-EA-097<br/>BandiEConcorsi)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_097
  UC_EA_097 -.->|extend| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il Cittadino si è autenticato nel sistema comunale
- Il Cittadino ha avuto accesso al sistema comunale.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino accede alla schermata iniziale per poter visionare la possibilità di visionare le associazioni che affiancano la Protezione Civile.
2. **[SISTEMA]** Il sistema risponde all'esigenza permettendo al Cittadino di visualizzare tutte le associazioni che fanno capo alla Protezione Civile e che assumono personale, con una piccola immagine dell'associazione, con accanto la possibilità di ricevere il download del bando messo a disposizione dalla associazione in questione.
3. **[ACT-CITTADINO]** Il Cittadino prende atto di ciò che fornisce la scheda, e sceglie da quale, tra le associazioni messe a disposizione, ricevere notizie per una eventuale assunzione o partecipazione al concorso, circa le modalità dello stesso.
4. **[SISTEMA]** Il sistema risponde a tale esigenza permettendogli di visualizzare il bando di concorso corrispondente.

## Relazioni e Flussi alternativi

- **Include:** nessuna
- **Estende:** `UC-EA-139`
- **Alternative:**
  - `UC-EA-097.A01` → `UC-EA-139`: Il Cittadino non riesce a visualizzare la schermata introduttiva con tutte le associazioni e pertanto, verrà esteso il caso d'uso ServizioNonDisponibile che gestisce i casi di failure tecniche.

## Postcondizioni

- Il Cittadino ha completato il download del bando che è associato univocamente alla associazione per cui ha scelto di partecipare
- Il Cittadino non riesce a visualizzare la schermata introduttiva con tutte le associazioni e pertanto, verrà esteso il caso d'uso ServizioNonDisponibile che gestisce i casi di failure tecniche.

## Requisiti di qualità

- `QR-01` `[performance]`: Il Cittadino riesce a visualizzare la pagina in modo corretto, ciò significa che i tempi di risposta del sistema sono nell'ordine dei centesimi di secondo, OR Il Cittadino non riesce a visualizzare correttamente la schermata introduttiva e pertanto il sistema impiegherebbe tempo di risposta nell'ordine dei secondi, da un minimo di 3 ad un massimo di 7.
