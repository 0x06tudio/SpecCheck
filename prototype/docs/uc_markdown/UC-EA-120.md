# UC-EA-120 — ContestaMulta

- **ID artefatto:** `EA120`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA120.txt` (`sha256: d0d03483041b...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_120(UC-EA-120<br/>ContestaMulta)
    UC_EA_139(UC-EA-139)
    UC_EA_125(UC-EA-125)
  end
  ACT_CITTADINO --> UC_EA_120
  UC_EA_120 -.->|include| UC_EA_139
  UC_EA_120 -.->|extend| UC_EA_125
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il Cittadino si è autenticato nel sistema.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino clicca sul pulsante per accedere alla funzionalità di gestione online delle multe.
2. **[SISTEMA]** Il Sistema redirige il cittadino verso la sezione desiderata.
3. **[ACT-CITTADINO]** Il Cittadino clicca sul pulsante per il pagamento online delle multe.
4. **[SISTEMA]** Il Sistema effettua una ricerca delle multe a carico del Cittadino presenti nel database per le quali non è ancora pervenuto il pagamento.
5. **[ACT-CITTADINO]** Il Cittadino seleziona la multa per la quale desidera effettuare una contestazione.
6. **[SISTEMA]** Il Sistema mostra tutte le informazioni disponibili relative alla multa, oltre al form da compilare per la contestazione.
7. **[ACT-CITTADINO]** Il Cittadino inserisce le informazioni necessarie.
8. **[SISTEMA]** Il Sistema verifica la correttezza delle informazioni, inoltra la richiesta di contestazione a chi di dovere e notifica il tutto al Cittadino.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-139`
- **Estende:** `UC-EA-125`
- **Alternative:**
  - `UC-EA-120.A01` → `UC-EA-125`: Questo caso d'uso estende PagamentoMulte ed è invocato quando il cittadino clicca sul bottone relativo alla contestazione delle multe
  - `UC-EA-120.A02` → `UC-EA-139`: Nel caso in cui vi siano errori generici il sistema chiama il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- Questo caso d'uso estende PagamentoMulte ed è invocato quando il cittadino clicca sul bottone relativo alla contestazione delle multe
- Nel caso in cui vi siano errori generici il sistema chiama il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti
