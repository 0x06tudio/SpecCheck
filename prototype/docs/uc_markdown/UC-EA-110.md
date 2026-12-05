# UC-EA-110 — Rifiuti

- **ID artefatto:** `EA110`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA110.txt` (`sha256: c4006e649d3f...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_110(UC-EA-110<br/>Rifiuti)
    UC_EA_115(UC-EA-115)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_110
  UC_EA_110 -.->|include| UC_EA_115
  UC_EA_110 -.->|extend| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il Cittadino è autenticato nel sistema comunale
- Il Cittadino ha avuto accesso al sistema comunale.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino accede alla scheda informativa perché vuole conoscere l'effettiva situazione dei rifiuti del suo comune, e se ovviamente, l'ambiente è tutelato dalla Protezione Civile con l'aiuto degli enti comunali.
2. **[SISTEMA]** Il sistema risponde a tale esigenza con una schermata ampia e descrittiva dove vengono puntualizzati gli obiettivi della Giunta Comunale e note informative sui pericoli di incendi dei rifiuti, e di che tipo è la raccolta dei rifiuti nel proprio comune. Inoltre, è possibile visionare il caso d'uso VisualizzaRisultatiTossicologiciAmbiental i.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-115`
- **Estende:** `UC-EA-139`
- **Alternative:**
  - `UC-EA-110.A01` → `UC-EA-139`: Il Cittadino non riesce a visualizzare la schermata e pertanto viene esteso il caso d'uso ServizioNonDisponibile, che gestisce i casi di failure tecniche.

## Postcondizioni

- Il Cittadino è soddisfatto delle informazioni che ha ricevuto dalla scheda descrittiva
- Il Cittadino non riesce a visualizzare la schermata e pertanto viene esteso il caso d'uso ServizioNonDisponibile, che gestisce i casi di failure tecniche.

## Requisiti di qualità

- `QR-01` `[performance]`: I tempi di risposta sono da ricercarsi nell'ordine dei centesimi di secondo se avviene la corretta visualizzazione della pagina, OR Nell'ordine dei secondi, dai 3 ai 6, se non riesce a visionare tale schermata.

## Note di normalizzazione

- relazione risolta per prefisso: VisualizzaRisultatiTossicologiciAmbiental -> VisualizzaRisultatiTossicologiciAmbientali
