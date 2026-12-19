# UC-EA-133 — RichiestaTOSAPRifiutata

- **ID artefatto:** `EA133`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA133.txt` (`sha256: 31da2767c31f...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_IMPIEGATO([ACT-IMPIEGATO])
  subgraph SYS["eANCI"]
    UC_EA_133(UC-EA-133<br/>RichiestaTOSAPRifiutata)
    UC_EA_131(UC-EA-131)
  end
  ACT_IMPIEGATO --> UC_EA_133
  UC_EA_133 -.->|include| UC_EA_131
```

## Attori

- **Principali:** `ACT-IMPIEGATO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- L'Impiegato si è autenticato nel sistema.
- RichiestaTOSAPRifiutata include il caso d'uso RichiestaTOSAP

## Flusso principale

1. **[ACT-IMPIEGATO]** L'Impiegato visualizza la notifica ricevuta.
2. **[SISTEMA]** Il Sistema mostra all'Impiegato la richiesta effettuata dal cittadino.
3. **[ACT-IMPIEGATO]** L'Impiegato rileva un errore nella richiesta e rifiuta la richiesta.
4. **[SISTEMA]** Il Sistema invia una notifica al cittadino che ha richiesto il servizio.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-131`
- **Estende:** nessuna
- **Alternative:** nessuna

## Postcondizioni

- Il sistema notifica l'esito al cittadino

## Requisiti di qualità

- Non previsti

## Note di normalizzazione

- override manuale: EA133.json
