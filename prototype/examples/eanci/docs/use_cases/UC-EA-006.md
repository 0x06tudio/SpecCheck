# UC-EA-006 — InserimentoCittadino

- **ID artefatto:** `EA6`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA6.txt` (`sha256: 7e435a261c29...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_IMPIEGATO([ACT-IMPIEGATO])
  subgraph SYS["eANCI"]
    UC_EA_006(UC-EA-006<br/>InserimentoCittadino)
    UC_EA_138(UC-EA-138)
    UC_EA_139(UC-EA-139)
  end
  ACT_IMPIEGATO --> UC_EA_006
  UC_EA_006 -.->|include| UC_EA_138
  UC_EA_006 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-IMPIEGATO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- L'impiegato si è autenticato nel sistema.

## Flusso principale

1. **[ACT-IMPIEGATO]** L’impiegato accede al sistema, e attiva la procedura di registrazione del cittadino.
2. **[SISTEMA]** Il sistema visualizza il form per l’inserimento di un nuovo cittadino.
3. **[ACT-IMPIEGATO]** L’impiegato inserisce i dati del cittadino e sottomette la richiesta di registrazione.
4. **[SISTEMA]** Il sistema riceve il form, verifica che nel sistema non sia già presente il cittadino inserito dall’impiegato.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-138`, `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-006.A01` → `UC-EA-138`: Nel caso in cui l’impiegato inserisce una matricola già presente nel sistema, il sistema chiama il caso d’uso DatiErrati
  - `UC-EA-006.A02` → `UC-EA-139`: Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- Il sistema registra l’Impiegato
- Nel caso in cui l’impiegato inserisce una matricola già presente nel sistema, il sistema chiama il caso d’uso DatiErrati
- Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- `QR-01` `[length, format]`: La stringa del nome può contiene caratteri [ a..z A..Z ' àéèìòù ] ed ha lunghezza minore a 30 caratteri e non è vuota.
- `QR-02` `[length]`: La stringa del cognome può contenere caratteri [ a..z A..Z ' àéèìòù ] ed ha una lunghezza minore di 30 caratteri e non vuota.
- `QR-03` `[length]`: La stringa del Codice Fiscale deve essere vigente alle normative ed ha una lunghezza di 16 caratteri.
- `QR-04` `[format]`: La stringa della data di nascita deve essere una data esistente e deve essere formata da gg/mm/aaaa di tipo numerico (gg da 1 a 31, mm da 1 a 12, aaaa dal 1900 ad oggi).
- `QR-05` `[length]`: La stringa del luogo di nascita può contenere caratteri [ a..z A..Z ' àéèìòù ] ed una lunghezza minore di 30 caratteri e non vuota.
- `QR-06` `[length, format]`: La stringa dell'email ha formato x@x.x ed ha una lunghezza minore di 30 caratteri e non vuota.
- `QR-07` `[existence, length]`: La stringa ID del Nucleo Familiare deve essere presente nel sistema deve contenere solo caratteri numerici e deve essere maggiore di 0.
