# UC-EA-004 — CancellazioneCittadino

- **ID artefatto:** `EA4`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA4.txt` (`sha256: b1c40eb1249a...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_IMPIEGATO([ACT-IMPIEGATO])
  subgraph SYS["eANCI"]
    UC_EA_004(UC-EA-004<br/>CancellazioneCittadino)
    UC_EA_139(UC-EA-139)
  end
  ACT_IMPIEGATO --> UC_EA_004
  UC_EA_004 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-IMPIEGATO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- L'impiegato si è autenticato nel sistema. Questo caso d’uso include RicercaCittadino e si verifica quando l'impiegato vuole cancellare un cittadino.

## Flusso principale

1. **[ACT-IMPIEGATO]** L'impiegato preme il pulsante di cancellazione cittadino.
2. **[SISTEMA]** Il sistema chiede all'impiegato una conferma.
3. **[ACT-IMPIEGATO]** L'impiegato conferma l'operazione.
4. **[SISTEMA]** Il sistema cancella il cittadino.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-004.A01` → `UC-EA-139`: Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- L'impiegato non conferma l'operazione
- Il sistema cancella il cittadino
- Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti

## Note di normalizzazione

- relazione non risolta: RicercaCittadino
- override manuale: EA4.json
