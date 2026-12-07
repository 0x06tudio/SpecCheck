# UC-EA-002 — AutenticazioneCittadino

- **ID artefatto:** `EA2`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA2.txt` (`sha256: 3a2dbe4c5969...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_002(UC-EA-002<br/>AutenticazioneCittadino)
    UC_EA_138(UC-EA-138)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_002
  UC_EA_002 -.->|include| UC_EA_138
  UC_EA_002 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il cittadino ha avuto accesso nel sistema.

## Flusso principale

1. **[ACT-CITTADINO]** Il cittadino accede alla sessione di autenticazione.
2. **[SISTEMA]** Il sistema mostra il form di login per l'immissione dei dati (nome utente e password).
3. **[ACT-CITTADINO]** Il cittadino inserisce i dati e sottomette la richiesta di autenticazione.
4. **[SISTEMA]** Il sistema verifica l'esattezza dei dati e consente l'accesso al cittadino.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-138`, `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-002.A01` → `UC-EA-138`: Nel caso in cui il cittadino inserisce login e/o password errati il sistema chiama il caso d’uso DatiErrati
  - `UC-EA-002.A02` → `UC-EA-139`: Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- Il cittadino ha effettuato il login con successo
- Nel caso in cui il cittadino inserisce login e/o password errati il sistema chiama il caso d’uso DatiErrati
- Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- `QR-01` `[existence, length, format]`: La stringa del username è presente nel sistema, è ben formata contiene caratteri [a..zA..Z0..9 .-_]edhalunghezza minore di 30 caratteri e non è vuota.
- `QR-02` `[range, existence, length, format]`: La stringa della password è presente nel sistema, è ben formata contiene caratteri [a..zA..Z0..9.-_ * +!?,:; àèéìòù ] ed ha una lunghezza compresa tra 8 e 15caratteri.
