# UC-EA-038 — SmarrimentoCartaD'identita

- **ID artefatto:** `EA38`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA38.txt` (`sha256: 94319322d685...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  ACT_IMPIEGATO([ACT-IMPIEGATO])
  subgraph SYS["eANCI"]
    UC_EA_038(UC-EA-038<br/>SmarrimentoCartaD'identita)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_038
  ACT_IMPIEGATO --> UC_EA_038
  UC_EA_038 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** `ACT-IMPIEGATO`
- **Sistema:** `eANCI`

## Precondizioni

- Il Cittadino deve essere autenticato nel sistema.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino preme sul bottone Smarrimento carta d'identità.
2. **[SISTEMA]** Il sistema invia direttamente una notifica di smarrimento della carta all'impiegato competente.
3. **[ACT-CITTADINO]** Il cittadino si reca all'ufficio dell'impiegato con una copia della denuncia di smarrimento.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-038.A01` → `UC-EA-139`: Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- Il Sistema crea il documento da consegnare all'ufficio competente
- Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti
