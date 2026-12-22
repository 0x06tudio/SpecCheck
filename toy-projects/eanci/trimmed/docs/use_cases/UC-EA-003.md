# UC-EA-003 — AutenticazioneImpiegato

- **ID artefatto:** `EA3`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA3.txt` (`sha256: 58f43dc668e4...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_IMPIEGATO([ACT-IMPIEGATO])
  subgraph SYS["eANCI"]
    UC_EA_003(UC-EA-003<br/>AutenticazioneImpiegato)
    UC_EA_138(UC-EA-138)
    UC_EA_139(UC-EA-139)
  end
  ACT_IMPIEGATO --> UC_EA_003
  UC_EA_003 -.->|include| UC_EA_138
  UC_EA_003 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-IMPIEGATO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- L'impiegato ha avuto accesso al sistema

## Flusso principale

1. **[ACT-IMPIEGATO]** L'impiegato accede alla sessione di autenticazione.
2. **[SISTEMA]** Il sistema mostra la form di login per l'immissione dei dati (nome utente e password).
3. **[ACT-IMPIEGATO]** L'impiegato inserisci inserisce i dati e sottomette la richiesta di autenticazione.
4. **[SISTEMA]** Il sistema verifica l'esattezza dei dati e consente l'accesso all'impiegato.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-138`, `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-003.A01` → `UC-EA-138`: Nel caso in cui l’impiegato inserisce login e/o password errati il sistema chiama il caso d’uso DatiErrati
  - `UC-EA-003.A02` → `UC-EA-139`: Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- L'impiegato ha effettuato il Login con successo
- Nel caso in cui l’impiegato inserisce login e/o password errati il sistema chiama il caso d’uso DatiErrati
- Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- `QR-01` `[existence, length, format]`: La stringa del username è presente nel sistema, è ben formata contiene caratteri [a..zA..Z0..9 .-_]edhalunghezza minore di 30 caratteri e non è vuota.
- `QR-02` `[range, existence, length, format]`: La stringa della password è presente nel sistema, è ben formata contiene caratteri [a..zA..Z0..9.-_ * +!?,:; àèéìòù ] ed ha una lunghezza compresa tra 8 e 15caratteri.
