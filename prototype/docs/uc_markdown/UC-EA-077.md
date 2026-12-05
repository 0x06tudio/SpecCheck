# UC-EA-077 — InserimentoInformazione

- **ID artefatto:** `EA77`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA77.txt` (`sha256: 748537ab82c3...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_IMPIEGATO([ACT-IMPIEGATO])
  subgraph SYS["eANCI"]
    UC_EA_077(UC-EA-077<br/>InserimentoInformazione)
    UC_EA_139(UC-EA-139)
  end
  ACT_IMPIEGATO --> UC_EA_077
  UC_EA_077 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-IMPIEGATO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Questo caso richiede che l'impiegato ha effettuato la procedura di autenticazione.

## Flusso principale

1. **[ACT-IMPIEGATO]** L'impiegato richiede l'inserimento di una nuova news.
2. **[SISTEMA]** Il sistema visualizza un form per la sottomissione della richiesta.
3. **[ACT-IMPIEGATO]** L'impiegato inserisce i dati relativi alla nuova news in un form.
4. **[SISTEMA]** Il sistema riceve il form, e inserisce la news nel sistema

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-077.A01` → `UC-EA-139`: Qualora si verificasse un errore nella richiesta d'inserimento il sistema chiama il caso d'uso ServizioNonDisponibile

## Postcondizioni

- Il sistema ha eseguito l'inserimento della news
- Qualora si verificasse un errore nella richiesta d'inserimento il sistema chiama il caso d'uso ServizioNonDisponibile

## Requisiti di qualità

- Non previsti
