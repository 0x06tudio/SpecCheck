# UC-EA-040 — RichiestaTesseraElettorale

- **ID artefatto:** `EA40`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA40.txt` (`sha256: da85180e8fad...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  ACT_IMPIEGATO([ACT-IMPIEGATO])
  subgraph SYS["eANCI"]
    UC_EA_040(UC-EA-040<br/>RichiestaTesseraElettorale)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_040
  ACT_IMPIEGATO --> UC_EA_040
  UC_EA_040 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** `ACT-IMPIEGATO`
- **Sistema:** `eANCI`

## Precondizioni

- Il Cittadino deve essere autenticato nel sistema.
- La tessera elettorale non è stata inviata.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino preme sul bottone Tessera Elettorale.
2. **[SISTEMA]** Il sistema mostra il form per la richiesta della tessera.
3. **[ACT-CITTADINO]** Il cittadino conferma l'operazione
4. **[SISTEMA]** Il sistema invia una notifica all'impiegato.
5. **[ACT-CITTADINO]** Il cittadino riceverà la tessera elettorale che verrà consegnata al proprio domicilio.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-040.A01` → `UC-EA-139`: Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- Il Sistema avvisa l'impiegato
- Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti
