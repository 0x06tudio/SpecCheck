# UC-EA-129 — RichiestaIPPAAccettata

- **ID artefatto:** `EA129`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA129.txt` (`sha256: aafe368de28b...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_IMPIEGATO([ACT-IMPIEGATO])
  subgraph SYS["eANCI"]
    UC_EA_129(UC-EA-129<br/>RichiestaIPPAAccettata)
    UC_EA_128(UC-EA-128)
  end
  ACT_IMPIEGATO --> UC_EA_129
  UC_EA_129 -.->|include| UC_EA_128
```

## Attori

- **Principali:** `ACT-IMPIEGATO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- L'Impiegato si è autenticato nel sistema. RichiestaIPPAAccettata include il caso d'uso RichiestaIPPA

## Flusso principale

1. **[ACT-IMPIEGATO]** L'Impiegato visualizza la notifica ricevuta.
2. **[SISTEMA]** Il Sistema mostra all'Impiegato la richiesta effettuata dal cittadino.
3. **[ACT-IMPIEGATO]** L'Impiegato certifica la validità della richiesta controllando l'esattezza dei dati e abilita la procedura burocratica per la richiesta del servizio.
4. **[SISTEMA]** Il Sistema invia una e-mail di conferma al cittadino che ha richiesto il servizio.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-128`
- **Estende:** nessuna
- **Alternative:** nessuna

## Postcondizioni

- Il sistema notifica l'esito al cittadino.

## Requisiti di qualità

- Non previsti

## Note di normalizzazione

- override manuale: EA129.json
