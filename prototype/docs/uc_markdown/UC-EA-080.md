# UC-EA-080 — Comunicazioni

- **ID artefatto:** `EA80`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA80.txt` (`sha256: 01cb5f000d0f...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  ACT_IMPIEGATO([ACT-IMPIEGATO])
  subgraph SYS["eANCI"]
    UC_EA_080(UC-EA-080<br/>Comunicazioni)
    UC_EA_138(UC-EA-138)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_080
  ACT_IMPIEGATO --> UC_EA_080
  UC_EA_080 -.->|include| UC_EA_138
  UC_EA_080 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** `ACT-IMPIEGATO`
- **Sistema:** `eANCI`

## Precondizioni

- Il cittadino si è autenticato nel sistema

## Flusso principale

1. **[ACT-CITTADINO]** Il cittadino accede all'area delle comunicazioni mediante l'apposito link
2. **[SISTEMA]** Il sistema visualizza la form per l'inserimento dei dati necessari per la comunicazione (es. comunicazione di inizio lavori,D.I.A., comunicazione di fine lavori...)
3. **[ACT-CITTADINO]** Il cittadino inserisce i dati richiesti
4. **[SISTEMA]** Il sistema verifica correttezza e completezza dei dati quindi mostra una schermata di riepilogo oppure attiva il caso d'uso DatiErrati.
5. **[ACT-CITTADINO]** Il cittadino conferma l'operazione
6. **[SISTEMA]** Il sistema visualizza il modulo per la stampa
7. **[SISTEMA]** Il sistema invia all'impiegato competente un messaggio di notifica della richiesta
8. **[ACT-CITTADINO]** Il cittadino effettua la stampa da consegnare all'ufficio comunale con una marca da bollo

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-138`, `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-080.A01` → `UC-EA-138`: nel caso in cui i dati inseriti siano scorretti il sistema richiama il caso d'uso DatiErrati
  - `UC-EA-080.A02` → `UC-EA-139`: nel caso di fallimenti tecnici il sistema richiama il caso d'uso ServizioNonDisponibile

## Postcondizioni

- Il sistema visualizza il modulo per la stampa Il sistema invia all'impiegato competente un messaggio di notifica della richiesta
- nel caso in cui i dati inseriti siano scorretti il sistema richiama il caso d'uso DatiErrati
- nel caso di fallimenti tecnici il sistema richiama il caso d'uso ServizioNonDisponibile

## Requisiti di qualità

- Non previsti
