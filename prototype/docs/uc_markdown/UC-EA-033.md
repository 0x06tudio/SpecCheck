# UC-EA-033 — RichiestaCertificati

- **ID artefatto:** `EA33`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA33.txt` (`sha256: f841a636f07b...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_033(UC-EA-033<br/>RichiestaCertificati)
    UC_EA_138(UC-EA-138)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_033
  UC_EA_033 -.->|include| UC_EA_138
  UC_EA_033 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il cittadino si è autenticato nel sistema.

## Flusso principale

1. **[ACT-CITTADINO]** Il cittadino seleziona uno specifico certificato(certificati anagrafici, certificati di stato civile).
2. **[SISTEMA]** Il sistema visualizza il form per l'inserimento dei dati della persona interessata.
3. **[ACT-CITTADINO]** Il cittadino inserisce i dati della persona interessata.
4. **[SISTEMA]** Il sistema mostra una schermata con il certificato richiesto.
5. **[ACT-CITTADINO]** Il cittadino seleziona la modalità di pagamento e di spedizione.
6. **[SISTEMA]** Il sistema invia il certificato.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-138`, `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-033.A01` → `UC-EA-138`: Nel caso in cui la persona interessata non è stata trovata il sistema chiama il caso d’uso DatiErrati
  - `UC-EA-033.A02` → `UC-EA-139`: Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- Il sistema invia il certificato
- Nel caso in cui la persona interessata non è stata trovata il sistema chiama il caso d’uso DatiErrati
- Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- `QR-01` `[range, length]`: La stringa cognome può contenere caratteri come [ a..z A..Z ' àéèìòù ] ed una lunghezza compresa tra 1 e 30 caratteri.
- `QR-02` `[range, length]`: La stringa nome può contenere caratteri come [ a..z A..Z ' àéèìòù ] ed una lunghezza compresa tra 1 e 30 caratteri.
- `QR-03` `[length]`: La stringa luogo nascita può contenere caratteri come [ a..z A..Z ' àéèìòù ] ed una lunghezza di minimo un carattere.
- `QR-04` `[length]`: La stringa provincia di nascita può contenere caratteri come [ a..z A..Z ' àéèìòù ] ed una lunghezza di almeno un carattere.
- `QR-05` `[format]`: La stringa data di nascita deve essere realmente esistente e formata da gg/mm/ aaaa di tipo numerico (gg da 1 a 31, mm da 1 a 12, aaaa dal 1900 ad oggi).
- `QR-06` `[length]`: La stringa residenza può contenere caratteri [ a..z A..Z ' àéèìòù . ] e deve avere la lunghezza di almeno un carattere.
- `QR-07` `[length]`: La stringa provincia di residenza può contenere caratteri come [ a..z A..Z ' àéèìòù ] ed una lunghezza di almeno un carattere.
- `QR-08` `[length]`: La stringa indirizzo può contenere caratteri come [ a..z A..Z ' àéèìòù ] ed una lunghezza di almeno un carattere.
