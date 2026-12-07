# UC-EA-136 — Modulistica

- **ID artefatto:** `EA136`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA136.txt` (`sha256: d00737ccebb9...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_136(UC-EA-136<br/>Modulistica)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_136
  UC_EA_136 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il Cittadino ha effettuato il login.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino clicca sul pulsante per accedere sezione dedicata alla modulistica.
2. **[SISTEMA]** Il Sistema redirige il Cittadino verso la sezione richiesta e mostra i vari moduli disponibili per il download.
3. **[ACT-CITTADINO]** Il Cittadino seleziona il modulo desiderato.
4. **[SISTEMA]** Il Sistema avvia il download.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-136.A01` → `UC-EA-139`: Nel caso in cui vi siano errori di tipo generale il sistema chiama il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- Il download è stato inizializzato
- Nel caso in cui vi siano errori di tipo generale il sistema chiama il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti

## Note di normalizzazione

- override manuale: EA136.json
