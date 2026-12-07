# UC-EA-001 — AutenticazioneAmministratore

- **ID artefatto:** `EA1`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA1.txt` (`sha256: e14458fd8492...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_AMMINISTRATORE([ACT-AMMINISTRATORE])
  subgraph SYS["eANCI"]
    UC_EA_001(UC-EA-001<br/>AutenticazioneAmministratore)
    UC_EA_138(UC-EA-138)
    UC_EA_139(UC-EA-139)
  end
  ACT_AMMINISTRATORE --> UC_EA_001
  UC_EA_001 -.->|include| UC_EA_138
  UC_EA_001 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-AMMINISTRATORE`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- L’ amministratore ha avuto accesso al sistema.

## Flusso principale

1. **[ACT-AMMINISTRATORE]** L’amministratore accede al sistema.
2. **[SISTEMA]** Il sistema visualizza il form di login per l'immissione dei dati (nome utente e password).
3. **[ACT-AMMINISTRATORE]** L’ amministratore inserisce i dati e sottomette la richiesta di autenticazione.
4. **[SISTEMA]** Il sistema riceve il form, verifica i dati e consente l’accesso all’amministratore al sistema con i permessi di accesso specificati.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-138`, `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-001.A01` → `UC-EA-138`: Nel caso in cui l’amministratore inserisce login e/o password errati il sistema chiama il caso d’uso DatiErrati
  - `UC-EA-001.A02` → `UC-EA-139`: Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- Il sistema consente l’accesso all'amministratore
- Nel caso in cui l’amministratore inserisce login e/o password errati il sistema chiama il caso d’uso DatiErrati
- Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- `QR-01` `[existence, length, format]`: La stringa del username è presente nel sistema, è ben formata contiene caratteri [a..zA..Z0..9 .-_]edhalunghezza minore di 30 caratteri e non è vuota.
- `QR-02` `[range, existence, length, format]`: La stringa della password è presente nel sistema, è ben formata contiene caratteri [a..zA..Z0..9.-_ * +!?,:; àèéìòù ] ed ha una lunghezza compresa tra 8 e 15caratteri.
