# UC-EA-037 — RinnovoCardaD'identita

- **ID artefatto:** `EA37`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA37.txt` (`sha256: abcadb140d7e...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  ACT_IMPIEGATO([ACT-IMPIEGATO])
  subgraph SYS["eANCI"]
    UC_EA_037(UC-EA-037<br/>RinnovoCardaD'identita)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_037
  ACT_IMPIEGATO --> UC_EA_037
  UC_EA_037 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** `ACT-IMPIEGATO`
- **Sistema:** `eANCI`

## Precondizioni

- Il Cittadino deve essere autenticato nel sistema.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino preme sul bottone Rinnovo carta d'identità.
2. **[SISTEMA]** Il sistema invia direttamente una richiesta di rinnovo da parte del cittadino all'impiegato competente.
3. **[ACT-CITTADINO]** Il cittadino si reca allo sportello per rinnovare la carta d'identità.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-037.A01` → `UC-EA-139`: Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- Il Sistema crea il documento da consegnare all'ufficio competente
- Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti
