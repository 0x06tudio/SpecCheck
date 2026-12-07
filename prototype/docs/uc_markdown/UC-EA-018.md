# UC-EA-018 — ModificaPasswordImpiegato

- **ID artefatto:** `EA18`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA18.txt` (`sha256: 23fbb9d8381f...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_IMPIEGATO([ACT-IMPIEGATO])
  subgraph SYS["eANCI"]
    UC_EA_018(UC-EA-018<br/>ModificaPasswordImpiegato)
    UC_EA_138(UC-EA-138)
    UC_EA_139(UC-EA-139)
  end
  ACT_IMPIEGATO --> UC_EA_018
  UC_EA_018 -.->|include| UC_EA_138
  UC_EA_018 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-IMPIEGATO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- L’ impiegato si è autenticato nel sistema.

## Flusso principale

1. **[ACT-IMPIEGATO]** L'impiegato vuole modificare la password e preme il bottone modifica password.
2. **[SISTEMA]** Il sistema visualizza il form per l'inserimento della vecchia password e della nuova.
3. **[ACT-IMPIEGATO]** L’impiegato inserisce la vecchia password, la nuova password e preme il tasto di conferma.
4. **[SISTEMA]** Il sistema notifica che la password è stata modificata.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-138`, `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-018.A01` → `UC-EA-138`: Nel caso in cui l’impiegato inserisce una password minore di 8 caratteri oppure la vecchia password è errata, il sistema chiama il caso d’uso DatiErrati
  - `UC-EA-018.A02` → `UC-EA-139`: Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- La password è modificata
- Nel caso in cui l’impiegato inserisce una password minore di 8 caratteri oppure la vecchia password è errata, il sistema chiama il caso d’uso DatiErrati
- Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti
