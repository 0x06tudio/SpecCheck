# UC-EA-042 — PraticaAccettata

- **ID artefatto:** `EA42`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA42.txt` (`sha256: 3d3c53c51539...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_IMPIEGATO([ACT-IMPIEGATO])
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_042(UC-EA-042<br/>PraticaAccettata)
    UC_EA_139(UC-EA-139)
    UC_EA_049(UC-EA-049)
    UC_EA_048(UC-EA-048)
    UC_EA_058(UC-EA-058)
    UC_EA_045(UC-EA-045)
    UC_EA_050(UC-EA-050)
    UC_EA_047(UC-EA-047)
    UC_EA_057(UC-EA-057)
  end
  ACT_IMPIEGATO --> UC_EA_042
  ACT_CITTADINO --> UC_EA_042
  UC_EA_042 -.->|include| UC_EA_139
  UC_EA_042 -.->|include| UC_EA_049
  UC_EA_042 -.->|include| UC_EA_048
  UC_EA_042 -.->|include| UC_EA_058
  UC_EA_042 -.->|include| UC_EA_045
  UC_EA_042 -.->|include| UC_EA_050
  UC_EA_042 -.->|include| UC_EA_047
  UC_EA_042 -.->|include| UC_EA_057
```

## Attori

- **Principali:** `ACT-IMPIEGATO`
- **Secondari:** `ACT-CITTADINO`
- **Sistema:** `eANCI`

## Precondizioni

- L'Impiegato è loggato nel sistema, ha selezionato una pratica in attesa.

## Flusso principale

1. **[ACT-IMPIEGATO]** L'Impiegato accetta la pratica.
2. **[SISTEMA]** Il sistema imposta la pratica come accettata. Quindi invia una notifica al Cittadino.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-139`, `UC-EA-049`, `UC-EA-048`, `UC-EA-058`, `UC-EA-045`, `UC-EA-050`, `UC-EA-047`, `UC-EA-057`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-042.A01` → `UC-EA-139`: Il sistema ha riscontrato un errore non previsto quindi chiama il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- E' stata inviata la notifica al Cittadino
- Il sistema ha riscontrato un errore non previsto quindi chiama il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti
