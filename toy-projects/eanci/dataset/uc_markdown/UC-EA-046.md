# UC-EA-046 — AssegnoMalattia

- **ID artefatto:** `EA46`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA46.txt` (`sha256: 4d21d6f2595d...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_UTENTE([ACT-UTENTE])
  subgraph SYS["eANCI"]
    UC_EA_046(UC-EA-046<br/>AssegnoMalattia)
    UC_EA_139(UC-EA-139)
  end
  ACT_UTENTE --> UC_EA_046
  UC_EA_046 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-UTENTE`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- L'utente ha avuto accesso al sistema e ha selezionato la funzionalità Assistenza Sociale.

## Flusso principale

1. **[ACT-UTENTE]** L'utente seleziona “Richiesta assegno malattia”.
2. **[SISTEMA]** Il sistema mostra la pagina con le informazioni per la richiesta all'ufficio INPS dell'assegno di malattia, permettendo inoltre di stampare il tutto.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-046.A01` → `UC-EA-139`: Il sistema ha riscontrato un errore non previsto quindi chiama il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- L'utente ha visualizzato la pagina
- Il sistema ha riscontrato un errore non previsto quindi chiama il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti
