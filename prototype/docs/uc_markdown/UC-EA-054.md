# UC-EA-054 — MostraPraticaAttesaImpiegato

- **ID artefatto:** `EA54`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA54.txt` (`sha256: 68dc5e263826...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_IMPIEGATO([ACT-IMPIEGATO])
  subgraph SYS["eANCI"]
    UC_EA_054(UC-EA-054<br/>MostraPraticaAttesaImpiegato)
    UC_EA_044(UC-EA-044)
    UC_EA_042(UC-EA-042)
    UC_EA_043(UC-EA-043)
    UC_EA_139(UC-EA-139)
  end
  ACT_IMPIEGATO --> UC_EA_054
  UC_EA_054 -.->|include| UC_EA_044
  UC_EA_054 -.->|include| UC_EA_042
  UC_EA_054 -.->|include| UC_EA_043
  UC_EA_054 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-IMPIEGATO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Questo caso d'uso include il caso d'uso VisualizzaPraticheAttesaImpiegato.

## Flusso principale

1. **[SISTEMA]** Il sistema mostra le informazioni riguardanti la pratica selezionata con le relative opzioni di accettazione o rifiuto pratica.
2. **[ACT-IMPIEGATO]** L'Impiegato può Accettare o Respingere la pratica se è già completa di tutta la documentazione, le firme necessarie e dopo averla verificata. Inoltre può stampare i dati della pratica se necessario.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-044`, `UC-EA-042`, `UC-EA-043`, `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-054.A01` → `UC-EA-042`: L'Impiegato Accetta la pratica, viene invocato il caso d'uso “PraticaAccettata”
  - `UC-EA-054.A02` → `UC-EA-043`: L'Impiegato Respinge la pratica, viene invocato il caso d'uso “PraticaRespinta”
  - `UC-EA-054.A03` → `UC-EA-139`: Il sistema ha riscontrato un errore non previsto quindi chiama il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- L'Impiegato Accetta la pratica, viene invocato il caso d'uso “PraticaAccettata”
- L'Impiegato Respinge la pratica, viene invocato il caso d'uso “PraticaRespinta”
- Il sistema ha riscontrato un errore non previsto quindi chiama il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti
