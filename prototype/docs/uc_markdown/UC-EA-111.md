# UC-EA-111 — Rischi

- **ID artefatto:** `EA111`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA111.txt` (`sha256: fe257756f1fe...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_111(UC-EA-111<br/>Rischi)
    UC_EA_105(UC-EA-105)
    UC_EA_117(UC-EA-117)
    UC_EA_114(UC-EA-114)
    UC_EA_112(UC-EA-112)
    UC_EA_106(UC-EA-106)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_111
  UC_EA_111 -.->|include| UC_EA_105
  UC_EA_111 -.->|include| UC_EA_117
  UC_EA_111 -.->|include| UC_EA_114
  UC_EA_111 -.->|include| UC_EA_112
  UC_EA_111 -.->|include| UC_EA_106
  UC_EA_111 -.->|extend| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il Cittadino è autenticato nel sistema comunale
- Il Cittadino ha avuto accesso al sistema comunale.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino accede alla schermata circa i significati dei rischi di cui si occupa la Protezione Civile, con immagini specifiche per ogni categoria di pericolo, e video di come opera durante le operazioni di soccorso.
2. **[SISTEMA]** Il sistema risponde alla richiesta del Cittadino, con una schermata dove sono presenti cause, significati, circa le frane, alluvioni, e fenomeni di erosione costiera, e video di interventi.
3. **[ACT-CITTADINO]** Il Cittadino, dopo aver visionato la scheda descrittiva può voler conoscere le cause di altri pericoli di cui l'organo si occupa e pertanto decide di visionarle attivando, i casi d'uso Incendi, Vulcanico, Sismico, SanitarioAntropico,MonitoraggioIdro- pluviometrico.
4. **[SISTEMA]** Il sistema mette a disposizione anche delle ulteriori schede informative su altri pericoli di cui si occupa la Protezione Civile.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-105`, `UC-EA-117`, `UC-EA-114`, `UC-EA-112`, `UC-EA-106`
- **Estende:** `UC-EA-139`
- **Alternative:**
  - `UC-EA-111.A01` → `UC-EA-139`: Il Cittadino non ha possibilità di visualizzare la schermata iniziale, pertanto verrà esteso il caso d'uso ServizioNonDisponibile, che gestisce I casi di failure tecniche.

## Postcondizioni

- Il Cittadino è soddisfatto della scheda informativa e decide di richiamare le schede circa gli altri pericoli di cui si occupa la Protezione Civile
- Il Cittadino non ha possibilità di visualizzare la schermata iniziale, pertanto verrà esteso il caso d'uso ServizioNonDisponibile, che gestisce I casi di failure tecniche.

## Requisiti di qualità

- `QR-01` `[performance]`: Il Cittadino visualizza in modo corretto la sezione iniziale dei rischi, pertanto, il sistema impiega tempo nell'ordine dei centesimi di secondo per soddisfare l'esigenza, OR Se, la visualizzazione della sezione non avviene, il sistema impiega secondi in un range che va da 3-7.
