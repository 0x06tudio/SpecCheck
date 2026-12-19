# UC-EA-017 — ModificaPasswordCittadino

- **ID artefatto:** `EA17`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA17.txt` (`sha256: b2b9dfb329ef...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_017(UC-EA-017<br/>ModificaPasswordCittadino)
    UC_EA_138(UC-EA-138)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_017
  UC_EA_017 -.->|include| UC_EA_138
  UC_EA_017 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il cittadino si è autenticato nel sistema.

## Flusso principale

1. **[ACT-CITTADINO]** Il cittadino vuole modificare la password e preme il bottone modifica password.
2. **[SISTEMA]** Il sistema visualizza il form per l'inserimento della vecchia password e della nuova.
3. **[ACT-CITTADINO]** Il cittadino inserisce la vecchia password, la nuova password e preme il tasto di conferma.
4. **[SISTEMA]** Il sistema notifica che la password è stata modificata.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-138`, `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-017.A01` → `UC-EA-138`: Nel caso in cui il cittadino inserisce una password minore di 8 caratteri oppure la vecchia password è errata, il sistema chiama il caso d’uso DatiErrati
  - `UC-EA-017.A02` → `UC-EA-139`: Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- La password è modificata
- Nel caso in cui il cittadino inserisce una password minore di 8 caratteri oppure la vecchia password è errata, il sistema chiama il caso d’uso DatiErrati
- Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- `QR-01` `[range, length, format]`: La stringa della password è formata da [a..zA..Z0..9.-_ * +!?,:; àèéòù ] ed ha una lunghezza compresa tra 8 e 15 caratteri.
- `QR-02` `[cross-field]`: La stringa non è coerente con la password inserita.
