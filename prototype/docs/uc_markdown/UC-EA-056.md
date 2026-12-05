# UC-EA-056 — QualificaReduceGuerra

- **ID artefatto:** `EA56`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA56.txt` (`sha256: 5cc02e4f5a8f...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_UTENTE([ACT-UTENTE])
  subgraph SYS["eANCI"]
    UC_EA_056(UC-EA-056<br/>QualificaReduceGuerra)
    UC_EA_033(UC-EA-033)
    UC_EA_139(UC-EA-139)
  end
  ACT_UTENTE --> UC_EA_056
  UC_EA_056 -.->|include| UC_EA_033
  UC_EA_056 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-UTENTE`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- L'utente ha avuto accesso al sistema e ha selezionato la funzionalità Assistenza Sociale.

## Flusso principale

1. **[ACT-UTENTE]** L'utente seleziona la funzionalità “Richiesta riconoscimento qualifica di reduce o orfano di lavoro”.
2. **[SISTEMA]** Il sistema mostra le informazioni e i relativi moduli da scaricare e da inviare alla Prefettura,offrendo la possibilità di stampare il tutto. Inoltre mostra un link diretto alla pagina per la richiesta dell'Atto di nascita, al certificato di residenza e al certificato di morte.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-033`, `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-056.A01` → `UC-EA-033`: L'utente ha selezionato uno dei link diretti ai vari certificati (atto di nascita, certificato di residenza, certificato di morte) richiamando quindi il caso d'uso RichiestaCertificati
  - `UC-EA-056.A02` → `UC-EA-139`: Il sistema ha riscontrato un errore non previsto quindi chiama il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- L'utente ha visualizzato la pagina
- L'utente ha selezionato uno dei link diretti ai vari certificati (atto di nascita, certificato di residenza, certificato di morte) richiamando quindi il caso d'uso RichiestaCertificati
- Il sistema ha riscontrato un errore non previsto quindi chiama il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti
