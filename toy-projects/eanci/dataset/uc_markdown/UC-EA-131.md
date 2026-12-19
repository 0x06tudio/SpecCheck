# UC-EA-131 — RichiestaTOSAP

- **ID artefatto:** `EA131`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA131.txt` (`sha256: 3570038a60d7...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  ACT_IMPIEGATO([ACT-IMPIEGATO])
  subgraph SYS["eANCI"]
    UC_EA_131(UC-EA-131<br/>RichiestaTOSAP)
    UC_EA_132(UC-EA-132)
    UC_EA_133(UC-EA-133)
    UC_EA_139(UC-EA-139)
    UC_EA_138(UC-EA-138)
  end
  ACT_CITTADINO --> UC_EA_131
  ACT_IMPIEGATO --> UC_EA_131
  UC_EA_131 -.->|include| UC_EA_132
  UC_EA_131 -.->|include| UC_EA_133
  UC_EA_131 -.->|include| UC_EA_139
  UC_EA_131 -.->|include| UC_EA_138
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** `ACT-IMPIEGATO`
- **Sistema:** `eANCI`

## Precondizioni

- Il Cittadino si è autenticato nel sistema.

## Flusso principale

1. **[ACT-CITTADINO]** II Cittadino clicca sul pulsante per accedere all'area di richiesta dei servizi del comune.
2. **[SISTEMA]** Il Sistema redirige il cittadino verso la sezione necessaria.
3. **[ACT-CITTADINO]** Il Cittadino seleziona la sezione dedicata alla richiesta di Tassa per l’Occupazione del Suolo e delle Aree Pubbliche.
4. **[SISTEMA]** Il Sistema mostra il form della relativa richiesta,ricavando automaticamente i dati necessari.
5. **[ACT-CITTADINO]** Il Cittadino inserisce ulteriori dati necessari alla corretta compilazione del form,conferma la correttezza delle informazioni e invia la richiesta.
6. **[SISTEMA]** Il Sistema notifica all'impiegato la richiesta.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-132`, `UC-EA-133`, `UC-EA-139`, `UC-EA-138`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-131.A01` → `UC-EA-132`: L'impiegato riceve la pratica e sceglie se accettarla o meno,richiamando rispettivamente il caso d'uso RichiestaTOSAPAccettata RichiestaTOSAPRifiutata
  - `UC-EA-131.A02` → `UC-EA-133`: L'impiegato riceve la pratica e sceglie se accettarla o meno,richiamando rispettivamente il caso d'uso RichiestaTOSAPAccettata RichiestaTOSAPRifiutata
  - `UC-EA-131.A03` → `UC-EA-139`: Nel caso in cui vi siano errori generali il o sistema chiama il caso d'uso ServizioNonDisponibile
  - `UC-EA-131.A04` → `UC-EA-138`: Nel caso in cui vi siano errori nei dati inseriti dall'utente il sistema chiama il caso d'uso DatiErrati.

## Postcondizioni

- L'impiegato riceve la pratica e sceglie se accettarla o meno,richiamando rispettivamente il caso d'uso RichiestaTOSAPAccettata RichiestaTOSAPRifiutata
- Nel caso in cui vi siano errori generali il o sistema chiama il caso d'uso ServizioNonDisponibile
- Nel caso in cui vi siano errori nei dati inseriti dall'utente il sistema chiama il caso d'uso DatiErrati.

## Requisiti di qualità

- Non previsti
