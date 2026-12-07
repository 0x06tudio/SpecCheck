# UC-EA-108 — NumeriUtili

- **ID artefatto:** `EA108`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA108.txt` (`sha256: c45fb3a2f56e...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_108(UC-EA-108<br/>NumeriUtili)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_108
  UC_EA_108 -.->|extend| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il Cittadino è autenticato nel sistema comunale
- Il Cittadino ha avuto accesso al sistema comunale.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino accede a questa pagina per usufruire dei recapiti telefonici da contattare in caso di pericolo di qualsiasi genere.
2. **[SISTEMA]** Il sistema risponde permettendo la visualizzazione di una scheda descrittiva con i numeri di telefonici degli enti che si occupano dell'incolumità del Cittadino stesso.
3. **[ACT-CITTADINO]** Il Cittadino accedendo a questa schermata può, inoltre, visualizzare consigli, e procedure standard, suddivisi per categorie, circa la corretta comunicazione tra lui e l'interlocutore addetto al Call Center di un determinato organo comunale.
4. **[SISTEMA]** Il sistema risponde con una schermata di supporto all'emergenza corrispondente al servizio che il Cittadino decide di contattare.

## Relazioni e Flussi alternativi

- **Include:** nessuna
- **Estende:** `UC-EA-139`
- **Alternative:**
  - `UC-EA-108.A01` → `UC-EA-139`: Nel caso in cui il sistema non riesca a far visualizzare la scheda informativa circa numeri da chiamare in caso di emergenza, viene esteso il caso d'uso SerivizioNonDisponibile, che gestisce i casi di failure tecniche.

## Postcondizioni

- Il Cittadino è soddisfatto del servizio offertogli e visualizza la schermata dei numeri utili e dei consigli che gli vengono forniti
- Nel caso in cui il sistema non riesca a far visualizzare la scheda informativa circa numeri da chiamare in caso di emergenza, viene esteso il caso d'uso SerivizioNonDisponibile, che gestisce i casi di failure tecniche.

## Requisiti di qualità

- `QR-01` `[performance]`: Il sistema risponde al servizio richiesto dal Cittadino in pochi centesimi di secondo se la descrizione dei numeri utili, viene visualizzata correttamente.
- `QR-02` `[performance]`: Se ciò, invece, non avviene, il sistema gestisce l'eccezione nell'ordine di 5-8 secondi per far capire all'utente che c'è qualche problema nella richiesta del servizio.

## Note di normalizzazione

- relazione risolta da mappa manuale: SerivizioNonDisponibile
