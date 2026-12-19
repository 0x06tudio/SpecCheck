# UC-EA-019 — RecuperaPasswordCittadino

- **ID artefatto:** `EA19`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA19.txt` (`sha256: 6fc7407c2f98...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_019(UC-EA-019<br/>RecuperaPasswordCittadino)
    UC_EA_138(UC-EA-138)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_019
  UC_EA_019 -.->|include| UC_EA_138
  UC_EA_019 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il cittadino si è autenticato nel sistema.

## Flusso principale

1. **[ACT-CITTADINO]** Il cittadino ha dimenticato la password e preme sul bottone Recupera Password.
2. **[SISTEMA]** Il sistema mostra la schermata per il recupero della password che richiede l'inserimento del nome utente e del codice della carta d'identità.
3. **[ACT-CITTADINO]** Il cittadino inserisce i suoi dati e preme il tasto di conferma.
4. **[SISTEMA]** Il sistema verifica la correttezza dei dati e invia la password all'indirizzo email del cittadino.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-138`, `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-019.A01` → `UC-EA-138`: Nel caso in cui l’amministratore inserisce una matricola non presente nel sistema, il sistema chiama il caso d’uso DatiErrati
  - `UC-EA-019.A02` → `UC-EA-139`: Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- Il sistema ha inviato la password
- Nel caso in cui l’amministratore inserisce una matricola non presente nel sistema, il sistema chiama il caso d’uso DatiErrati
- Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- `QR-01` `[existence, length, format]`: La stringa del username presente nel sistema e associata al possessore della carta d'identità, è ben formata contiene caratteri[a..zA..Z0..9 .-_]edha lunghezza minore di 30 caratteri e non è vuota.
- `QR-02` `[existence, length, format]`: La stringa della Carta d'Identità è presente nel sistema, è formata da XXnnnnnnn (X= lettera n= numero) ed ha una lunghezza uguale a 9 caratteri.
