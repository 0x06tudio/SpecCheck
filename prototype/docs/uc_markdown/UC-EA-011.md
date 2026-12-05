# UC-EA-011 — ModificaCittadino

- **ID artefatto:** `EA11`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA11.txt` (`sha256: 3f742cfe54b1...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_IMPIEGATO([ACT-IMPIEGATO])
  subgraph SYS["eANCI"]
    UC_EA_011(UC-EA-011<br/>ModificaCittadino)
    UC_EA_139(UC-EA-139)
  end
  ACT_IMPIEGATO --> UC_EA_011
  UC_EA_011 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-IMPIEGATO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- L'impiegato si è autenticato nel sistema. Questo caso d’uso include RicercaCittadino e si verifica quando il l'impiegato vuole modificare un cittadino

## Flusso principale

1. **[ACT-IMPIEGATO]** L'impiegato preme il pulsante di modifica cittadino.
2. **[SISTEMA]** Il sistema mostra un form per la modifica del cittadino.
3. **[ACT-IMPIEGATO]** L'impiegato inserisce i dati.
4. **[SISTEMA]** Il sistema salva le modifiche apportate.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-011.A01` → `UC-EA-139`: Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- Il sistema modifica il cittadino
- Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti

## Note di normalizzazione

- relazione non risolta: RicercaCittadino
