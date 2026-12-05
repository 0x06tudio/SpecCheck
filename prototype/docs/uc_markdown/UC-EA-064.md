# UC-EA-064 — InformazioniInformagiovani

- **ID artefatto:** `EA64`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA64.txt` (`sha256: e3fa3136a50c...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_064(UC-EA-064<br/>InformazioniInformagiovani)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_064
  UC_EA_064 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il cittadino ha effettuato l'accesso al sistema.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino richiede la visualizzazione dell'elenco delle notizie di informagiovani.
2. **[SISTEMA]** Il sistema permette di visualizzare l'elenco delle informazioni riguardanti: • gazzetta ufficiale speciale lavoro; • informazioni bandi concorso locali, • viaggi studio.
3. **[ACT-CITTADINO]** Il cittadino sceglie l'informazione desiderata.
4. **[SISTEMA]** Il sistema restituisce le informazioni riguardanti la notizia specificando: • data di pubblicazione del bando; • data di scadenza del bando; • descrizione

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-064.A01` → `UC-EA-139`: In caso di failure il sistema chiama SevizioNonDisponibile.

## Postcondizioni

- Il cittadino ha visionato le informazioni sulle iniziative
- In caso di failure il sistema chiama SevizioNonDisponibile.

## Requisiti di qualità

- Non previsti

## Note di normalizzazione

- relazione risolta da mappa manuale: SevizioNonDisponibile
- override manuale: EA64.json
