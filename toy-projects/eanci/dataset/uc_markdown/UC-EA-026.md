# UC-EA-026 — CambioDiResidenzaAltroComune

- **ID artefatto:** `EA26`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA26.txt` (`sha256: beb87fd45523...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  ACT_IMPIEGATO([ACT-IMPIEGATO])
  subgraph SYS["eANCI"]
    UC_EA_026(UC-EA-026<br/>CambioDiResidenzaAltroComune)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_026
  ACT_IMPIEGATO --> UC_EA_026
  UC_EA_026 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** `ACT-IMPIEGATO`
- **Sistema:** `eANCI`

## Precondizioni

- Il Cittadino si è autenticato nel sistema.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino preme sul bottone Cambio di residenza.
2. **[SISTEMA]** Il sistema mostra al cittadino il form da compilare.
3. **[ACT-CITTADINO]** Il cittadino inserisce i dati della sua nuova abitazione.
4. **[SISTEMA]** Il sistema notifica al cittadino il corretto invio della richiesta e questa viene memorizzata.
5. **[ACT-IMPIEGATO]** L'impiegato accede al sistema e visualizza la richiesta ricevuta.
6. **[ACT-IMPIEGATO]** L'impiegato verifica i dati, compila il documento con il resto dei dati da inserire e conferma l'operazione.
7. **[SISTEMA]** Il sistema salva il modulo e aggiorna i dati.
8. **[ACT-IMPIEGATO]** L'impiegato invia un documento con la richiesta effettuata dal cittadino all'impiegato dell'altro comune.
9. **[ACT-IMPIEGATO]** L'impiegato dell'altro comune verifica il documento e invia una notifica positiva all'altro impiegato e una notifica al cittadino.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-026.A01` → `UC-EA-139`: Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- Il Sistema crea il documento da consegnare all'ufficio competente
- Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- `QR-01` `[length]`: La stringa nome comune nuova residenza può contenere caratteri [ a..z A..Z ' àéèìòù . ] e la stringa deve essere non vuota.
- `QR-02` `[length]`: La stringa indirizzo può contenere caratteri [ a..z A..Z ' àéèìòù , . ] e la stringa deve essere non vuota.
- `QR-03` `[length]`: La stringa numero civico può contenere caratteri [ 0..9 A..Z ]e la stringa deve avere lunghezza minore di 5 caratteri.
- `QR-04` `[range, length]`: La stringa prefisso telefono può contenere solo caratteri numerici e deve essere compresa tra 2 e 5 cifre.
- `QR-05` `[range, length]`: La stringa numero telefono può contenere solo caratteri numerici e deve essere compresa tra 5 e 8 cifre.
- `QR-06` `[length]`: La stringa cognome componente familiare può comprendere caratteri [ a..z A..Z ' àéèìòù ] e avere una lunghezza massima di 30 carateri e non vuota. La stringa nome componente familiare può comprendere caratteri [ a..z A..Z ' àéèìòù ] e avere una lunghezza massima di 30 carateri e non vuota.
- `QR-07` `[length]`: La stringa luogo nascita comp familiare può contenere caratteri [ a..z A..Z ' àéèìòù . ] e deve essere lunga almeno un carattere.
- `QR-08` `[format]`: La stringa data nascita comp familiare deve essere una data esistente e deve avere un formato gg/mm/aaaa di tipo numerico (gg da 1 a 31, mm da 1 a 12, aaaa dal 1900 ad oggi) .
- `QR-09` `[length, format]`: La stringa codice carta richiedente esterno al comune deve essere formata da XXnnnnnnn (X= lettera n= numero) e deve avere una lunghezza di 9 caratteri.

## Note di normalizzazione

- override manuale: EA26.json
