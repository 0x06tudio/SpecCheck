# UC-EA-096 — AttivitàUtili

- **ID artefatto:** `EA96`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA96.txt` (`sha256: a61c38d594f3...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_096(UC-EA-096<br/>AttivitàUtili)
    UC_EA_098(UC-EA-098)
    UC_EA_110(UC-EA-110)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_096
  UC_EA_096 -.->|include| UC_EA_098
  UC_EA_096 -.->|include| UC_EA_110
  UC_EA_096 -.->|extend| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il Cittadino si è autenticato nel sistema comunale
- Il Cittadino ha avuto accesso al sistema.

## Flusso principale

1. **[ACT-CITTADINO]** Selezionando questo caso d'uso, il Cittadino accede ad una schermata di scelta di due casi d'uso: Boschi, Rifiuti
2. **[SISTEMA]** Il sistema mette a disposizione una semplice ed intuitiva schermata che permette di scegliere quale dei due servizi visitare, per aiutare indirettamente a mantenere accettabili, le condizioni ambientali comunali.
3. **[ACT-CITTADINO]** Il Cittadino sceglie uno dei due casi d'uso Boschi, o Rifiuti.
4. **[SISTEMA]** Il sistema risponde all'esigenza del Cittadino facendogli visualizzare la pagina desiderata che aveva richiesto.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-098`, `UC-EA-110`
- **Estende:** `UC-EA-139`
- **Alternative:**
  - `UC-EA-096.A01` → `UC-EA-098`: Il Cittadino ha correttamente visualizzato la schermata introduttiva e decide di accedere ad una delle schermate proposte richiamando il caso d'uso Boschi, o il caso d'uso Rifiuti.
  - `UC-EA-096.A02` → `UC-EA-110`: Il Cittadino ha correttamente visualizzato la schermata introduttiva e decide di accedere ad una delle schermate proposte richiamando il caso d'uso Boschi, o il caso d'uso Rifiuti.
  - `UC-EA-096.A03` → `UC-EA-139`: Il Cittadino non riesce a visualizzare la pagina introduttiva ai due casi d'uso, Boschi, Rifiuti e pertanto si estende il caso d'uso ServizioNonDisponibile che gestisce i casi di failure tecniche.

## Postcondizioni

- Il Cittadino ha correttamente visualizzato la schermata introduttiva e decide di accedere ad una delle schermate proposte richiamando il caso d'uso Boschi, o il caso d'uso Rifiuti.
- Il Cittadino non riesce a visualizzare la pagina introduttiva ai due casi d'uso, Boschi, Rifiuti e pertanto si estende il caso d'uso ServizioNonDisponibile che gestisce i casi di failure tecniche.

## Requisiti di qualità

- `QR-01` `[performance]`: I tempi di risposta del sistema sono da ricercarsi nell'ordine dei centesimi di secondo se il Cittadino visualizza in modo corretto la pagina di scelta su quale caso d'uso proiettarsi, OR I tempi di risposta sono rallentati a causa di problemi esterni e vanno nell'ordine dei secondi, dai 3 ai 7.
