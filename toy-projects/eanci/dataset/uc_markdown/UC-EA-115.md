# UC-EA-115 — VisualizzaRisultatiTossicologiciAmbientali

- **ID artefatto:** `EA115`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA115.txt` (`sha256: 884139be8fe5...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  ACT_UTENTEREGISTRATO([ACT-UTENTEREGISTRATO])
  subgraph SYS["eANCI"]
    UC_EA_115(UC-EA-115<br/>VisualizzaRisultatiTossicologiciAmbientali)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_115
  ACT_UTENTEREGISTRATO --> UC_EA_115
  UC_EA_115 -.->|extend| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`, `ACT-UTENTEREGISTRATO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il Cittadino, è autenticato nel sistema comunale
- Il Cittadino ha avuto accesso al sistema comunale.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino accede a tale scheda per potersi rendere conto personalmente della situazione ambientale del comune in cui risiede, se è tenuta sotto controllo, e quali sono i valori a rischio e del perché di questa situazione.
2. **[SISTEMA]** Il sistema risponde con una schermata descrittiva circa i valori tossicologici pervenuti dalle analisi chimiche e tossicologiche effettuate dalla Protezione Civile sull'ambiente e sul terreno comunale.

## Relazioni e Flussi alternativi

- **Include:** nessuna
- **Estende:** `UC-EA-139`
- **Alternative:**
  - `UC-EA-115.A01` → `UC-EA-139`: Il Cittadino non riesce a visualizzare la scheda e pertanto si estende il caso d'uso SerivizioNonDisponibile, che gestisce i casi di failure tecniche.

## Postcondizioni

- Il Cittadino è soddisfatto delle informazioni raccolte
- Il Cittadino non riesce a visualizzare la scheda e pertanto si estende il caso d'uso SerivizioNonDisponibile, che gestisce i casi di failure tecniche.

## Requisiti di qualità

- `QR-01` `[performance]`: I tempi di risposta del sistema sono accettabili e nell'ordine dei centesimi di secondo se la scheda viene correttamente visualizzata da chi ne ha fatto richiesta Mentre, se c'è stato qualche intoppo nella visualizzazione del caso d'uso, i tempi di risposta del sistema aumentano, nell'ordine dei secondi, da un minimo di 3 ad un massimo di 6.

## Note di normalizzazione

- relazione risolta da mappa manuale: SerivizioNonDisponibile
