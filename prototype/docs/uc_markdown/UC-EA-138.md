# UC-EA-138 — DatiErrati

- **ID artefatto:** `EA138`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA138.txt` (`sha256: 830485b6e3e4...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_138(UC-EA-138<br/>DatiErrati)
  end
  ACT_CITTADINO --> UC_EA_138
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Questo caso d'uso estende i casi d'uso, e gestisce i casi eccezionali di failure a causa di input errati.

## Flusso principale

1. **[SISTEMA]** Il sistema mostra un messaggio al video del terminale indicante che la richiesta immessa era incorretta.
2. **[ACT-CITTADINO]** Cittadino legge il messaggio di notifica.
3. **[SISTEMA]** Il sistema ripresenta il form di input.

## Relazioni e Flussi alternativi

- **Include:** nessuna
- **Estende:** nessuna
- **Alternative:** nessuna

## Postcondizioni

- Il form input è ripresentato.

## Requisiti di qualità

- Non previsti
