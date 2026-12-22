# UC-EA-052 — FondiVittimeUsura

- **ID artefatto:** `EA52`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA52.txt` (`sha256: 9258cea9d67b...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_UTENTE([ACT-UTENTE])
  subgraph SYS["eANCI"]
    UC_EA_052(UC-EA-052<br/>FondiVittimeUsura)
    UC_EA_139(UC-EA-139)
  end
  ACT_UTENTE --> UC_EA_052
  UC_EA_052 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-UTENTE`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- L'utente ha avuto accesso al sistema e ha selezionato la funzionalità Assistenza Sociale.

## Flusso principale

1. **[ACT-UTENTE]** L'utente seleziona la funzionalità “Richiesta assegnazione fondi di solidarietà per vittime di usure ed estorsioni”.
2. **[SISTEMA]** Il sistema mostra le informazioni e i relativi moduli da scaricare e da inviare alla Prefettura, offrendo in oltre la possibilità di stampare il tutto.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-052.A01` → `UC-EA-139`: Il sistema ha riscontrato un errore non previsto quindi chiama il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- L'utente ha visualizzato la pagina
- Il sistema ha riscontrato un errore non previsto quindi chiama il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti
