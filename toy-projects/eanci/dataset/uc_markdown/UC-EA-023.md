# UC-EA-023 — RegistrazioneCittadino

- **ID artefatto:** `EA23`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA23.txt` (`sha256: 8b2aabcdf12f...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_023(UC-EA-023<br/>RegistrazioneCittadino)
    UC_EA_138(UC-EA-138)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_023
  UC_EA_023 -.->|include| UC_EA_138
  UC_EA_023 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il cittadino ha avuto accesso al sistema.

## Flusso principale

1. **[ACT-CITTADINO]** Il cittadino accede al form di registrazione.
2. **[SISTEMA]** Il sistema mostra il form per la registrazione.
3. **[ACT-CITTADINO]** Il cittadino inserisce i suoi dati e preme il tasto di conferma.
4. **[SISTEMA]** Il sistema verifica la correttezza dei dati, li salva e invia una e-mail di registrazione avvenuta al cittadino.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-138`, `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-023.A01` → `UC-EA-138`: Nel caso in cui il cittadino inserisce dei dati errati, il sistema chiama il caso d’uso DatiErrati
  - `UC-EA-023.A02` → `UC-EA-139`: Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- Il sistema registra il cittadino
- Nel caso in cui il cittadino inserisce dei dati errati, il sistema chiama il caso d’uso DatiErrati
- Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- `QR-01` `[length, format]`: La stringa del nome corrispondente al nome del possessore della carta d'identità, è ben formata contiene caratteri [ a..z A..Z ' àéèìòù ] ed ha lunghezza minore di 30 caratteri e non è vuota.
- `QR-02` `[length, format]`: La stringa del cognome corrispondente al nome del possessore della carta d'identità, è ben formata contiene caratteri [ a..z A..Z ' àéèìòù ] ed ha lunghezza minore di 30 caratteri e non è vuota.
- `QR-03` `[length, format]`: La stringa del Codice Fiscale corrispondente all'effettivo codice fiscale del possessore, è conforme alle normative ed ha lunghezza di 16 caratteri.
- `QR-04` `[existence, length, format]`: La stringa della Carta d'Identità è presente nel sistema, è formata da XXnnnnnnn (X= lettera n= numero) ed ha una lunghezza di 9 caratteri.
- `QR-05` `[length, format]`: La stringa dell'email è composta da x@x.x ed ha una lunghezza minore di 31 caratteri e non è vuota.
- `QR-06` `[unique, existence, length, format]`: La stringa del username non è già presente nel sistema, è ben formata contiene caratteri [ a..z A..Z 0..9 . - _ ] ed ha lunghezza minore di 30 caratteri e non è vuota.
- `QR-07` `[range, length, format]`: La stringa della password è ben formata contiene caratteri [ a..z A..Z 0..9 . - _ * + ! ? , : ; àèéìòù]edhauna lunghezza compresa tra 8 e 15 caratteri.
