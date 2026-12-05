# UC-EA-041 — VisualizzazionePratica

- **ID artefatto:** `EA41`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA41.txt` (`sha256: 0c3e38b0e1c2...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_041(UC-EA-041<br/>VisualizzazionePratica)
    UC_EA_028(UC-EA-028)
    UC_EA_029(UC-EA-029)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_041
  UC_EA_041 -.->|include| UC_EA_028
  UC_EA_041 -.->|include| UC_EA_029
  UC_EA_041 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il cittadino si è autenticato nel sistema.

## Flusso principale

1. **[ACT-CITTADINO]** Il cittadino clicca sul bottone visualizza pratiche(Carta d'Identità, Cambio Residenza).
2. **[SISTEMA]** Il sistema visualizza una schermata con le pratiche che riguardano il cittadino.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-028`, `UC-EA-029`, `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-041.A01` → `UC-EA-028`: Nel caso in cui il cittadino vuole cancellare una pratica, il sistema chiama il caso d’uso CancellaPratica
  - `UC-EA-041.A02` → `UC-EA-029`: Nel caso in cui il cittadino vuole modificare una pratica, il sistema chiama il caso d’uso ModificaPratica
  - `UC-EA-041.A03` → `UC-EA-139`: Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- Il cittadino visualizza la schermata
- Nel caso in cui il cittadino vuole cancellare una pratica, il sistema chiama il caso d’uso CancellaPratica
- Nel caso in cui il cittadino vuole modificare una pratica, il sistema chiama il caso d’uso ModificaPratica
- Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti
