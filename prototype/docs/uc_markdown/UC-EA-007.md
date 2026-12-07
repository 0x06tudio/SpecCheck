# UC-EA-007 — InserimentoImpiegato

- **ID artefatto:** `EA7`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA7.txt` (`sha256: 2f3a4f30f5f8...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_AMMINISTRATORE([ACT-AMMINISTRATORE])
  subgraph SYS["eANCI"]
    UC_EA_007(UC-EA-007<br/>InserimentoImpiegato)
    UC_EA_138(UC-EA-138)
    UC_EA_139(UC-EA-139)
  end
  ACT_AMMINISTRATORE --> UC_EA_007
  UC_EA_007 -.->|include| UC_EA_138
  UC_EA_007 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-AMMINISTRATORE`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- L'amministratore si è autenticato nel sistema.

## Flusso principale

1. **[ACT-AMMINISTRATORE]** L’amministratore accede al sistema, tramite terminale amministrativo, e attiva la procedura di registrazione dell’Impiegato.
2. **[SISTEMA]** Il sistema visualizza il form per l’inserimento di un nuovo impiegato.
3. **[ACT-AMMINISTRATORE]** L’Amministratore inserisce i dati dell’Impiegato e sottomette la richiesta di registrazione.
4. **[SISTEMA]** Il sistema riceve il form, verifica che nel sistema non sia già presente la matricola inserita dall’Amministratore e genera una password, salva i dati inseriti e mostra una notifica dell’avvenuta registrazione con la password assegnata all’impiegato.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-138`, `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-007.A01` → `UC-EA-138`: Nel caso in cui l’Amministratore inserisce una matricola già presente nel sistema, il sistema chiama il caso d’uso DatiErrati
  - `UC-EA-007.A02` → `UC-EA-139`: Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- Il sistema registra l’Impiegato
- Nel caso in cui l’Amministratore inserisce una matricola già presente nel sistema, il sistema chiama il caso d’uso DatiErrati
- Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- `QR-01` `[length]`: La stringa del nome può contenere caratteri quali [ a..z A..Z ' àéèìòù ] e deve avere lunghezza minore di 31 e non vuota.
- `QR-02` `[length]`: La stringa del cognome può contenere caratteri quali [ a..z A..Z ' àéèìòù ] e deve avere lunghezza minore di 31 e non vuota.
- `QR-03` `[length, format]`: La stringa dell'e-mail è formata da x@x.x ed ha una lunghezza minore di 3 caratteri.
- `QR-04` `[length]`: La stringa matricola contiene solo caratteri numerici è uguale a 6 caratteri.
- `QR-05` `[unique, existence, length, format]`: La stringa del username non è già presente nel sistema, è ben formata contiene caratteri [ a..z A..Z 0..9 . - _ ] ed ha lunghezza minore di 31 caratteri e non è vuota.
- `QR-06` `[range, length, format]`: La stringa della password è ben formata contiene caratteri [ a..z A..Z 0..9 . - _ * + ! ? , : ; àèéìòù]edhauna lunghezza compresa tra 8 e 15 caratteri.
- `QR-07` `[cross-field]`: La stringa conferma password deve essere coerente con la password inserita.
