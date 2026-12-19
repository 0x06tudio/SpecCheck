# UC-EA-083 — VisionePianoRegolatore

- **ID artefatto:** `EA83`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA83.txt` (`sha256: c81ec4cb1b81...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_083(UC-EA-083<br/>VisionePianoRegolatore)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_083
  UC_EA_083 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il cittadino ha avuto accesso al sistema

## Flusso principale

1. **[ACT-CITTADINO]** Il cittadino accede all'area Piano Regolatore mediante l'apposito link
2. **[SISTEMA]** il sistema visualizza il documento

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-083.A01` → `UC-EA-139`: nel caso di fallimenti tecnici il sistema richiama il caso d'uso ServizioNonDisponibile

## Postcondizioni

- Il sistema mostra il piano regolatore
- nel caso di fallimenti tecnici il sistema richiama il caso d'uso ServizioNonDisponibile

## Requisiti di qualità

- Non previsti
