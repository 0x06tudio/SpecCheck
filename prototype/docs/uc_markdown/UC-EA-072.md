# UC-EA-072 — CancellaInformazione

- **ID artefatto:** `EA72`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA72.txt` (`sha256: e3fb7ce43e59...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_IMPIEGATO([ACT-IMPIEGATO])
  subgraph SYS["eANCI"]
    UC_EA_072(UC-EA-072<br/>CancellaInformazione)
    UC_EA_139(UC-EA-139)
  end
  ACT_IMPIEGATO --> UC_EA_072
  UC_EA_072 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-IMPIEGATO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Questo caso richiede che l'impiegato ha effettuato la procedura di autenticazione.

## Flusso principale

1. **[ACT-IMPIEGATO]** L'impiegato richiede la cancellazione di una news.
2. **[SISTEMA]** Il sistema visualizza l'elenco delle news esistenti
3. **[ACT-IMPIEGATO]** L'impiegato sceglie una news.
4. **[SISTEMA]** Il sistema visualizza un form la conferma dell'operazione.
5. **[ACT-IMPIEGATO]** L'impiegato conferma l'operazione attraverso il form.
6. **[SISTEMA]** Il sistema riceve il form, e cancella i dati della news dal sistema

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-072.A01` → `UC-EA-139`: Qualora si verificasse un errore nella richiesta di cancellazione il sistema chiama il caso d'uso ServizioNonDisponibile

## Postcondizioni

- Il sistema ha eseguito la cancellazione della news
- Qualora si verificasse un errore nella richiesta di cancellazione il sistema chiama il caso d'uso ServizioNonDisponibile

## Requisiti di qualità

- Non previsti
