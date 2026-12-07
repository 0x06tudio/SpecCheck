# UC-EA-043 — PraticaRespinta

- **ID artefatto:** `EA43`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA43.txt` (`sha256: 3e44d76e2caa...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_IMPIEGATO([ACT-IMPIEGATO])
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_043(UC-EA-043<br/>PraticaRespinta)
    UC_EA_139(UC-EA-139)
    UC_EA_049(UC-EA-049)
    UC_EA_048(UC-EA-048)
    UC_EA_058(UC-EA-058)
    UC_EA_045(UC-EA-045)
    UC_EA_050(UC-EA-050)
    UC_EA_047(UC-EA-047)
    UC_EA_057(UC-EA-057)
  end
  ACT_IMPIEGATO --> UC_EA_043
  ACT_CITTADINO --> UC_EA_043
  UC_EA_043 -.->|include| UC_EA_139
  UC_EA_043 -.->|include| UC_EA_049
  UC_EA_043 -.->|include| UC_EA_048
  UC_EA_043 -.->|include| UC_EA_058
  UC_EA_043 -.->|include| UC_EA_045
  UC_EA_043 -.->|include| UC_EA_050
  UC_EA_043 -.->|include| UC_EA_047
  UC_EA_043 -.->|include| UC_EA_057
```

## Attori

- **Principali:** `ACT-IMPIEGATO`
- **Secondari:** `ACT-CITTADINO`
- **Sistema:** `eANCI`

## Precondizioni

- L'Impiegato è loggato nel sistema, ha selezionato una pratica in attesa.

## Flusso principale

1. **[ACT-IMPIEGATO]** L'Impiegato respinge la pratica.
2. **[SISTEMA]** Il sistema imposta la pratica come respinta. Quindi invia una notifica al Cittadino.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-139`, `UC-EA-049`, `UC-EA-048`, `UC-EA-058`, `UC-EA-045`, `UC-EA-050`, `UC-EA-047`, `UC-EA-057`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-043.A01` → `UC-EA-139`: Il sistema ha riscontrato un errore non previsto quindi chiama il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- E' stata inviata la notifica al Cittadino
- Il sistema ha riscontrato un errore non previsto quindi chiama il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti
