# UC-EA-090 — RichiestaServizioCatastale

- **ID artefatto:** `EA90`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA90.txt` (`sha256: fb26c183758d...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  ACT_IMPIEGATO([ACT-IMPIEGATO])
  subgraph SYS["eANCI"]
    UC_EA_090(UC-EA-090<br/>RichiestaServizioCatastale)
    UC_EA_138(UC-EA-138)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_090
  ACT_IMPIEGATO --> UC_EA_090
  UC_EA_090 -.->|include| UC_EA_138
  UC_EA_090 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** `ACT-IMPIEGATO`
- **Sistema:** `eANCI`

## Precondizioni

- Il cittadino si è autenticato nel sistema

## Flusso principale

1. **[ACT-CITTADINO]** Il cittadino accede all'area servizio catasto comunale mediante l'apposito link
2. **[SISTEMA]** Il sistema visualizza la form per l'inserimento dei dati necessari per la richiesta
3. **[ACT-CITTADINO]** Il cittadino inserisce i dati richiesti
4. **[SISTEMA]** Il sistema verifica correttezza e completezza dei dati quindi mostra una schermata di riepilogo oppure attiva il caso d'uso DatiErrati
5. **[ACT-CITTADINO]** Il cittadino conferma l'operazione
6. **[SISTEMA]** Il sistema visualizza il metodi di pagamento
7. **[ACT-CITTADINO]** Il cittadino effettua la scelta
8. **[SISTEMA]** Il sistema invia all'impiegato competente un messaggio di notifica della richiesta
9. **[SISTEMA]** Il sistema notifica al cittadino che la richiesta è stata inoltrata e la copia gli sarà a breve inviata

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-138`, `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-090.A01` → `UC-EA-138`: nel caso in cui i dati inseriti siano scorretti il sistema richiama il caso d'uso DatiErrati
  - `UC-EA-090.A02` → `UC-EA-139`: nel caso di fallimenti tecnici il sistema richiama il caso d'uso ServizioNonDisponibile

## Postcondizioni

- Il sistema visualizza un messaggio di avvenuta notifica della richiesta al cittadino Il sistema visualizza un messaggio di avvenuta notifica della richiesta all'impiegato
- nel caso in cui i dati inseriti siano scorretti il sistema richiama il caso d'uso DatiErrati
- nel caso di fallimenti tecnici il sistema richiama il caso d'uso ServizioNonDisponibile

## Requisiti di qualità

- Non previsti
