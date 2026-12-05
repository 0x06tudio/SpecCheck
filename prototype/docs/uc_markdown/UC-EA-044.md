# UC-EA-044 — VisualizzaPraticheAttesaImpiegato

- **ID artefatto:** `EA44`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA44.txt` (`sha256: 15c41cf139df...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_IMPIEGATO([ACT-IMPIEGATO])
  subgraph SYS["eANCI"]
    UC_EA_044(UC-EA-044<br/>VisualizzaPraticheAttesaImpiegato)
    UC_EA_054(UC-EA-054)
    UC_EA_139(UC-EA-139)
  end
  ACT_IMPIEGATO --> UC_EA_044
  UC_EA_044 -.->|include| UC_EA_054
  UC_EA_044 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-IMPIEGATO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- L'Impiegato si è loggato correttamente.

## Flusso principale

1. **[ACT-IMPIEGATO]** Impiegato seleziona “Visualizza Richieste in Attesa”
2. **[SISTEMA]** Il Sistema mostra la lista delle pratiche in attesa.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-054`, `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-044.A01` → `UC-EA-054`: L'Impiegato seleziona una richiesta in attesa e viene invocato il caso d'uso “MostraPraticaAttesaImpiegato”
  - `UC-EA-044.A02` → `UC-EA-139`: Il Sistema ha riscontrato un errore non previsto quindi chiama il caso d'uso ServizioNonDisponibile

## Postcondizioni

- L'Impiegato seleziona una richiesta in attesa e viene invocato il caso d'uso “MostraPraticaAttesaImpiegato”
- L'Impiegato torna alla schermata precedente
- Il Sistema ha riscontrato un errore non previsto quindi chiama il caso d'uso ServizioNonDisponibile

## Requisiti di qualità

- Non previsti
