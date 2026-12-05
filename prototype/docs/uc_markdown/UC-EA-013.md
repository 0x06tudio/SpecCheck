# UC-EA-013 — ModificaEMailCittadino

- **ID artefatto:** `EA13`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA13.txt` (`sha256: d35233f06dac...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_013(UC-EA-013<br/>ModificaEMailCittadino)
    UC_EA_138(UC-EA-138)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_013
  UC_EA_013 -.->|include| UC_EA_138
  UC_EA_013 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il cittadino si è autenticato nel sistema.

## Flusso principale

1. **[ACT-CITTADINO]** Il cittadino accede al form di modifica e-mail.
2. **[SISTEMA]** Il sistema mostra il form l'inserimento della nuova e-mail.
3. **[ACT-CITTADINO]** Il cittadino inserisce la nuova email e preme il tasto di conferma.
4. **[SISTEMA]** Il sistema aggiorna la nuova e-mail.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-138`, `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-013.A01` → `UC-EA-138`: Il sistema salva la nuova e-mail. ➢ Il sistema rileva un errore e richiama il caso d'uso DatiErrati
  - `UC-EA-013.A02` → `UC-EA-139`: Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- Il sistema salva la nuova e-mail. ➢ Il sistema rileva un errore e richiama il caso d'uso DatiErrati
- Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti

## Note di normalizzazione

- override manuale: EA13.json
