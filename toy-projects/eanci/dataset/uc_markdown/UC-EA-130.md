# UC-EA-130 — RichiestaIPPARifiutata

- **ID artefatto:** `EA130`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA130.txt` (`sha256: b79b74e2d947...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_IMPIEGATO([ACT-IMPIEGATO])
  subgraph SYS["eANCI"]
    UC_EA_130(UC-EA-130<br/>RichiestaIPPARifiutata)
    UC_EA_128(UC-EA-128)
  end
  ACT_IMPIEGATO --> UC_EA_130
  UC_EA_130 -.->|include| UC_EA_128
```

## Attori

- **Principali:** `ACT-IMPIEGATO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- L'Impiegato si è autenticato nel sistema. RichiestaIPPARifiutata include il caso d'uso RichiestaIPPA

## Flusso principale

1. **[ACT-IMPIEGATO]** L'Impiegato visualizza la notifica ricevuta.
2. **[SISTEMA]** Il Sistema mostra all'Impiegato la richiesta effettuata dal cittadino.
3. **[ACT-IMPIEGATO]** L'Impiegato rivela un errore nella richiesta e rifiuta la procedura la richiesta.
4. **[SISTEMA]** Il Sistema invia una notifica al cittadino che ha richiesto il servizio.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-128`
- **Estende:** nessuna
- **Alternative:** nessuna

## Postcondizioni

- Il sistema notifica l'esito al cittadino.

## Requisiti di qualità

- Non previsti

## Note di normalizzazione

- override manuale: EA130.json
