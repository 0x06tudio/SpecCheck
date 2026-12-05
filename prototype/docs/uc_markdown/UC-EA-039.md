# UC-EA-039 — SmarrimentoTesseraElettorale

- **ID artefatto:** `EA39`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA39.txt` (`sha256: 397debb388d6...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  ACT_IMPIEGATO([ACT-IMPIEGATO])
  subgraph SYS["eANCI"]
    UC_EA_039(UC-EA-039<br/>SmarrimentoTesseraElettorale)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_039
  ACT_IMPIEGATO --> UC_EA_039
  UC_EA_039 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** `ACT-IMPIEGATO`
- **Sistema:** `eANCI`

## Precondizioni

- Il Cittadino deve essere autenticato nel sistema.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino preme sul bottone Smarrimento tessera elettorale.
2. **[SISTEMA]** Il sistema invia direttamente una notifica di smarrimento della carta all'impiegato competente.
3. **[ACT-CITTADINO]** Il cittadino si reca all'ufficio dell'impiegato con una copia della denuncia di smarrimento.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-039.A01` → `UC-EA-139`: Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- Il Sistema crea il documento da consegnare all'ufficio competente
- Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti
