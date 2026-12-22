# UC-EA-128 — RichiestaIPPA

- **ID artefatto:** `EA128`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA128.txt` (`sha256: 4e9379d51296...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  ACT_IMPIEGATO([ACT-IMPIEGATO])
  subgraph SYS["eANCI"]
    UC_EA_128(UC-EA-128<br/>RichiestaIPPA)
    UC_EA_129(UC-EA-129)
    UC_EA_130(UC-EA-130)
    UC_EA_138(UC-EA-138)
  end
  ACT_CITTADINO --> UC_EA_128
  ACT_IMPIEGATO --> UC_EA_128
  UC_EA_128 -.->|include| UC_EA_129
  UC_EA_128 -.->|include| UC_EA_130
  UC_EA_128 -.->|include| UC_EA_138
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
3. **[ACT-CITTADINO]** Il Cittadino seleziona la sezione dedicata alla richiesta di Imposta sulla Pubblicità e le Pubbliche Affissioni.
4. **[SISTEMA]** Il Sistema mostra il form della relativa richiesta,ricavando automaticamente i dati necessari.
5. **[ACT-CITTADINO]** Il Cittadino inserisce ulteriori dati necessari alla corretta compilazione del form,conferma la correttezza delle informazioni e invia la richiesta.
6. **[SISTEMA]** Il Sistema notifica all'impiegato la richiesta.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-129`, `UC-EA-130`, `UC-EA-138`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-128.A01` → `UC-EA-129`: L'impiegato riceve la pratica e sceglie se accettarla o meno,richiamando rispettivamente il caso d'uso RichiestaIPPAAccettata RichiestaIPPARifiutata
  - `UC-EA-128.A02` → `UC-EA-130`: L'impiegato riceve la pratica e sceglie se accettarla o meno,richiamando rispettivamente il caso d'uso RichiestaIPPAAccettata RichiestaIPPARifiutata
  - `UC-EA-128.A03` → `UC-EA-138`: Nel caso in cui vi siano errori nei dati o inseriti dall'utente il sistema chiama il caso d'uso DatiErrati.

## Postcondizioni

- L'impiegato riceve la pratica e sceglie se accettarla o meno,richiamando rispettivamente il caso d'uso RichiestaIPPAAccettata RichiestaIPPARifiutata
- Nel caso in cui vi siano errori nei dati o inseriti dall'utente il sistema chiama il caso d'uso DatiErrati.

## Requisiti di qualità

- Non previsti
