# UC-EA-127 — RicercaVerbaliMulte

- **ID artefatto:** `EA127`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA127.txt` (`sha256: 0d25248b83f2...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_127(UC-EA-127<br/>RicercaVerbaliMulte)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_127
  UC_EA_127 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il Cittadino si è autenticato nel sistema.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino clicca sul pulsante per accedere alla funzionalità di gestione online delle multe.
2. **[SISTEMA]** Il Sistema redirige il cittadino verso la sezione desiderata.
3. **[ACT-CITTADINO]** Il Cittadino clicca sul pulsante per la ricerca dei verbali (solo a suo carico).
4. **[SISTEMA]** Il Sistema effettua una ricerca delle multe a carico del cittadino (pagate e non) presenti nel database e le mostra in una lista nella quale è possibile navigare per mostrare tutte le informazioni disponibili per una determinata multa.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-127.A01` → `UC-EA-139`: Nel caso in cui vi siano errori generici il sistema chiama il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- Il Sistema ha effettuato la ricerca
- Nel caso in cui vi siano errori generici il sistema chiama il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti

## Note di normalizzazione

- override manuale: EA127.json
