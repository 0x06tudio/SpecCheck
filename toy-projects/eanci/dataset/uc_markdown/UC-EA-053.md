# UC-EA-053 — IndennitaAccompagnamento

- **ID artefatto:** `EA53`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA53.txt` (`sha256: 9bc2fb2c8c82...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_UTENTE([ACT-UTENTE])
  subgraph SYS["eANCI"]
    UC_EA_053(UC-EA-053<br/>IndennitaAccompagnamento)
    UC_EA_036(UC-EA-036)
    UC_EA_033(UC-EA-033)
    UC_EA_139(UC-EA-139)
  end
  ACT_UTENTE --> UC_EA_053
  UC_EA_053 -.->|include| UC_EA_036
  UC_EA_053 -.->|include| UC_EA_033
  UC_EA_053 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-UTENTE`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- L'utente ha avuto accesso al sistema e ha selezionato la funzionalità Assistenza Sociale.

## Flusso principale

1. **[ACT-UTENTE]** L'utente seleziona “Richiesta indennità di accompagnamento”.
2. **[SISTEMA]** Il sistema mostra le informazioni relative alla pensione di invalidità e mostra il link per il download del relativo modulo da inviare all'INPS, fornendo la possibilità di stampare il tutto. Inoltre mostra i link diretti alla richiesta di stato di famiglia e di stato civile.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-036`, `UC-EA-033`, `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-053.A01` → `UC-EA-036`: L'utente ha selezionato uno dei link diretti quindi viene richiamato il caso d'uso RichiestaStatoDiFamiglia o RichiestaCertificato
  - `UC-EA-053.A02` → `UC-EA-033`: L'utente ha selezionato uno dei link diretti quindi viene richiamato il caso d'uso RichiestaStatoDiFamiglia o RichiestaCertificato
  - `UC-EA-053.A03` → `UC-EA-139`: Il sistema ha riscontrato un errore non previsto quindi chiama il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- L'utente ha visualizzato la pagina
- L'utente ha selezionato uno dei link diretti quindi viene richiamato il caso d'uso RichiestaStatoDiFamiglia o RichiestaCertificato
- Il sistema ha riscontrato un errore non previsto quindi chiama il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti

## Note di normalizzazione

- relazione risolta da mappa manuale: RichiestaCertificato
