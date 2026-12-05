# UC-EA-132 — RichiestaTOSAPAccettata

- **ID artefatto:** `EA132`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA132.txt` (`sha256: c4cb8e747259...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_IMPIEGATO([ACT-IMPIEGATO])
  subgraph SYS["eANCI"]
    UC_EA_132(UC-EA-132<br/>RichiestaTOSAPAccettata)
    UC_EA_131(UC-EA-131)
  end
  ACT_IMPIEGATO --> UC_EA_132
  UC_EA_132 -.->|include| UC_EA_131
```

## Attori

- **Principali:** `ACT-IMPIEGATO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- L'Impiegato si è autenticato nel sistema. RichiestaTOSAPAccettata include il caso d'uso RichiestaTOSAP

## Flusso principale

1. **[ACT-IMPIEGATO]** L'Impiegato visualizza la notifica ricevuta.
2. **[SISTEMA]** Il Sistema mostra all'Impiegato la richiesta effettuata dal cittadino.
3. **[ACT-IMPIEGATO]** L'Impiegato certifica la validità della richiesta controllando l'esattezza dei dati e abilita la procedura burocratica per la richiesta del servizio.
4. **[SISTEMA]** Il Sistema invia una e-mail di conferma al cittadino che ha richiesto il servizio.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-131`
- **Estende:** nessuna
- **Alternative:** nessuna

## Postcondizioni

- Il sistema notifica l'esito al cittadino

## Requisiti di qualità

- Non previsti

## Note di normalizzazione

- override manuale: EA132.json
