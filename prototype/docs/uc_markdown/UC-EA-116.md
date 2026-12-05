# UC-EA-116 — Volontariato

- **ID artefatto:** `EA116`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA116.txt` (`sha256: 4f40f2e27e37...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_116(UC-EA-116<br/>Volontariato)
    UC_EA_100(UC-EA-100)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_116
  UC_EA_116 -.->|include| UC_EA_100
  UC_EA_116 -.->|extend| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il Cittadino è autenticato nel sistema comunale
- Il Cittadino ha avuto accesso al sistema comunale.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino accede alla schermata introduttiva.
2. **[SISTEMA]** Il sistema risponde visualizzando la scheda descrittiva circa le informazioni di carattere generale su questo aspetto della Protezione Civile, e la possibilità di conoscere i prerequisiti per partecipare.
3. **[ACT-CITTADINO]** Il Cittadino prende coscienza di ciò che è scritto, e pertanto seleziona il link dove viene chiamato il caso d'uso ComeDiventareVolontari.
4. **[SISTEMA]** Il sistema risponde permettendogli la visualizzazione di questa descrizione.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-100`
- **Estende:** `UC-EA-139`
- **Alternative:**
  - `UC-EA-116.A01` → `UC-EA-100`: Il Cittadino prende atto delle informazioni ricevute e se accetta di chiamare il caso ComeDiventareVolontari , ridirezionato a tale scheda
  - `UC-EA-116.A02` → `UC-EA-139`: Il Cittadino non riesce a visualizzare la scheda descrittiva del caso d'uso Volontariato, e pertanto si estende il caso d'uso ServizioNonDisponibile che gestisce I casi di failure tecniche.

## Postcondizioni

- Il Cittadino prende atto delle informazioni ricevute e se accetta di chiamare il caso ComeDiventareVolontari , ridirezionato a tale scheda
- Il Cittadino prende atto d'uso viene delle informazioni che gli sono state fornite, ma esce dalla visualizzazione della schermata corrente
- Il Cittadino non riesce a visualizzare la scheda descrittiva del caso d'uso Volontariato, e pertanto si estende il caso d'uso ServizioNonDisponibile che gestisce I casi di failure tecniche.

## Requisiti di qualità

- `QR-01` `[performance]`: I tempi di risposta del sistema sono nell'ordine dei centesimi di secondo se il Cittadino riesce a visualizzare la pagina in modo corretto.
- `QR-02` `[performance]`: I tempi di risposta del sistema alla richiesta del Cittadino, aumentano nell'ordine dei secondi, variando da un minimo di 3 ad un max di 6.
