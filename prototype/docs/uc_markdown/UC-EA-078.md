# UC-EA-078 — ModificaInformazione

- **ID artefatto:** `EA78`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA78.txt` (`sha256: 2515a6286f0a...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_IMPIEGATO([ACT-IMPIEGATO])
  subgraph SYS["eANCI"]
    UC_EA_078(UC-EA-078<br/>ModificaInformazione)
    UC_EA_139(UC-EA-139)
  end
  ACT_IMPIEGATO --> UC_EA_078
  UC_EA_078 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-IMPIEGATO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Questo caso richiede che l'impiegato ha effettuato la procedura di autenticazione.

## Flusso principale

1. **[ACT-IMPIEGATO]** L'impiegato richiede la modifica di una news.
2. **[SISTEMA]** Il sistema visualizza l'elenco delle news esistenti
3. **[ACT-IMPIEGATO]** L'impiegato sceglie una news.
4. **[SISTEMA]** Il sistema visualizza un form per la modifica della news.
5. **[ACT-IMPIEGATO]** L'impiegato inserisce i dati relativi alla news in un form.
6. **[SISTEMA]** Il sistema riceve il form, e aggiorna i dati della news nel sistema

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-078.A01` → `UC-EA-139`: Qualora si verificasse un errore nella richiesta di modifica il sistema chiama il caso d'uso ServizioNonDisponibile

## Postcondizioni

- Il sistema ha eseguito la modifica della news
- Qualora si verificasse un errore nella richiesta di modifica il sistema chiama il caso d'uso ServizioNonDisponibile

## Requisiti di qualità

- Non previsti
