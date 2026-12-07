# UC-EA-014 — ModificaEMailImpiegato

- **ID artefatto:** `EA14`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA14.txt` (`sha256: a9beedfa15b7...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_IMPIEGATO([ACT-IMPIEGATO])
  subgraph SYS["eANCI"]
    UC_EA_014(UC-EA-014<br/>ModificaEMailImpiegato)
    UC_EA_138(UC-EA-138)
    UC_EA_139(UC-EA-139)
  end
  ACT_IMPIEGATO --> UC_EA_014
  UC_EA_014 -.->|include| UC_EA_138
  UC_EA_014 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-IMPIEGATO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- L' impiegato si è autenticato nel sistema.

## Flusso principale

1. **[ACT-IMPIEGATO]** L' impiegato accede al form di modifica e- mail.
2. **[SISTEMA]** Il sistema mostra il form l'inserimento della nuova e-mail.
3. **[ACT-IMPIEGATO]** Il impiegato inserisce la nuova email e preme il tasto di conferma.
4. **[SISTEMA]** Il sistema aggiorna la nuova e-mail.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-138`, `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-014.A01` → `UC-EA-138`: Il sistema salva la nuova e-mail . ➢ Il sistema rileva un errore e richiama il caso d'uso DatiErrati
  - `UC-EA-014.A02` → `UC-EA-139`: Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- Il sistema salva la nuova e-mail . ➢ Il sistema rileva un errore e richiama il caso d'uso DatiErrati
- Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti
