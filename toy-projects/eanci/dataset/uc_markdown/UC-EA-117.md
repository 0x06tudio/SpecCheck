# UC-EA-117 — Vulcanico

- **ID artefatto:** `EA117`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA117.txt` (`sha256: e3d3541ebb0d...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_117(UC-EA-117<br/>Vulcanico)
    UC_EA_107(UC-EA-107)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_117
  UC_EA_117 -.->|include| UC_EA_107
  UC_EA_117 -.->|extend| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il Cittadino è autenticato nel sistema comunale
- Il Cittadino ha avuto accesso al sistema comunale.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino accede a questa scheda, dal caso d'uso Rischi se intende conoscerne di più, circa la situazione vulcanica del proprio comune di appartenenza, e la possibilità di visualizzare le modalità di monitoraggio della Protezione Civile.
2. **[SISTEMA]** Il sistema risponde con la corretta visualizzazione di una schermata descrittiva circa i diversi tipi di eruzione di un vulcano, mettendo a disposizione, la possibilità di visualizzare l'attuale situazione vulcanica del comune.
3. **[ACT-CITTADINO]** Il Cittadino vuole conoscere le modalità di monitoraggio dei vulcani presenti, e pertanto, richiamerà il caso d'uso MonitoraggioVulcanico
4. **[SISTEMA]** Il sistema mette a disposizione del Cittadino un link al caso d'uso MonitoraggioVulcanico, per poter conoscere la reale situazione.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-107`
- **Estende:** `UC-EA-139`
- **Alternative:**
  - `UC-EA-117.A01` → `UC-EA-139`: Il Cittadino non riesce a visualizzare la scheda descrittiva della funzionalità Vulcanico, perciò si estende il caso d'uso ServizioNonDisponibile, che gestisce i casi di failure tecniche.

## Postcondizioni

- l Cittadino è soddisfatto delle informazioni che gli sono state fornite
- Il Cittadino non riesce a visualizzare la scheda descrittiva della funzionalità Vulcanico, perciò si estende il caso d'uso ServizioNonDisponibile, che gestisce i casi di failure tecniche.

## Requisiti di qualità

- `QR-01` `[performance]`: Il tempo di risposta del sistema è nell'ordine dei centesimi di secondo se il Cittadino visualizza in modo corretto la scheda con le componenti inerenti.
- `QR-02` `[performance]`: Il tempo di risposta al servizio richiesto cambia se il Cittadino non riesce a visualizzare correttamente la pagina descrittiva.
