# UC-EA-055 — PianoZonaAssistenza

- **ID artefatto:** `EA55`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA55.txt` (`sha256: 609ab2a383d1...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_UTENTE([ACT-UTENTE])
  subgraph SYS["eANCI"]
    UC_EA_055(UC-EA-055<br/>PianoZonaAssistenza)
    UC_EA_139(UC-EA-139)
  end
  ACT_UTENTE --> UC_EA_055
  UC_EA_055 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-UTENTE`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- L'utente avuto accesso al sistema.

## Flusso principale

1. **[ACT-UTENTE]** L'utente da remoto seleziona la funzionalità Assistenza Sociale selezionando “Piano di zona: servizi assistenza”
2. **[SISTEMA]** Il sistema mostra il piano di zona riguardante i servizi assistenziali.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-055.A01` → `UC-EA-139`: Il sistema ha riscontrato un errore non previsto quindi chiama il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- L'utente ritorna alla schermata precedente
- Il sistema ha riscontrato un errore non previsto quindi chiama il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti
