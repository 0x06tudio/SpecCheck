# UC-EA-086 — RichiestaAutorizzazioni

- **ID artefatto:** `EA86`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA86.txt` (`sha256: ce4502157c73...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  ACT_IMPIEGATO([ACT-IMPIEGATO])
  subgraph SYS["eANCI"]
    UC_EA_086(UC-EA-086<br/>RichiestaAutorizzazioni)
    UC_EA_138(UC-EA-138)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_086
  ACT_IMPIEGATO --> UC_EA_086
  UC_EA_086 -.->|include| UC_EA_138
  UC_EA_086 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** `ACT-IMPIEGATO`
- **Sistema:** `eANCI`

## Precondizioni

- Il cittadino si è autenticato nel sistema

## Flusso principale

1. **[ACT-CITTADINO]** Il cittadino accede all'area rilascio certificati e autorizzazioni mediante l'apposito link
2. **[SISTEMA]** Il sistema visualizza la form per l'inserimento dei dati necessari alla richiesta dell'autorizzazione (es. autorizzazione allacciamento alla rete idrica, autorizzazione allacciamento alla rete fognaria ...)
3. **[ACT-CITTADINO]** Il cittadino inserisce i dati richiesti
4. **[SISTEMA]** Il sistema verifica correttezza e completezza dei dati quindi mostra una schermata di riepilogo oppure attiva il caso d'uso DatiErrati
5. **[ACT-CITTADINO]** Il cittadino conferma l'operazione
6. **[SISTEMA]** Il sistema visualizza il modulo per la stampa
7. **[SISTEMA]** Il sistema invia all'impiegato competente un messaggio di notifica della richiesta
8. **[ACT-CITTADINO]** Il cittadino effettua la stampa da consegnare presso l'ufficio comunale con la marca da bollo e gli allegati

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-138`, `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-086.A01` → `UC-EA-138`: nel caso in cui i dati inseriti siano scorretti il sistema richiama il caso d'uso DatiErrati
  - `UC-EA-086.A02` → `UC-EA-139`: nel caso di fallimenti tecnici il sistema richiama il caso d'uso ServizioNonDisponibile

## Postcondizioni

- Il sistema visualizza il modulo per la stampa Il sistema invia all'impiegato competente un messaggio di notifica della richiesta
- nel caso in cui i dati inseriti siano scorretti il sistema richiama il caso d'uso DatiErrati
- nel caso di fallimenti tecnici il sistema richiama il caso d'uso ServizioNonDisponibile

## Requisiti di qualità

- Non previsti
