# UC-EA-125 — PagamentoMulte

- **ID artefatto:** `EA125`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA125.txt` (`sha256: 9b4d888e622a...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_125(UC-EA-125<br/>PagamentoMulte)
    UC_EA_126(UC-EA-126)
    UC_EA_120(UC-EA-120)
    UC_EA_138(UC-EA-138)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_125
  UC_EA_125 -.->|include| UC_EA_126
  UC_EA_125 -.->|include| UC_EA_120
  UC_EA_125 -.->|include| UC_EA_138
  UC_EA_125 -.->|include| UC_EA_139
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
5. **[ACT-CITTADINO]** Il Cittadino seleziona la multa per la quale desidera effettuare il pagamento.
6. **[SISTEMA]** Il Sistema mostra il form della multa e il relativo importo da pagare.
7. **[ACT-CITTADINO]** Il Cittadino verifica la correttezza delle informazioni e avvia la transazione, selezionando il metodo di pagamento preferito.
8. **[SISTEMA]** Il Sistema effettua la transazione e mostra un messaggio di avvenuto pagamento.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-126`, `UC-EA-120`, `UC-EA-138`, `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-125.A01` → `UC-EA-126`: Nel caso in cui vi sia un errore nell'inserimento dei dati o la disponibilità economica non è sufficiente a coprire il pagamento il Sistema chiama il caso d'uso PagamentoNonRiuscito
  - `UC-EA-125.A02` → `UC-EA-120`: Il Cittadino clicca sul bottone relativo alla contestazione di una determinata multa,in questo caso il Sistema chiama il caso d'uso ContestaMulta
  - `UC-EA-125.A03` → `UC-EA-138`: Nel caso in cui vi siano errori nei dati inseriti dal cittadino il sistema chiama il caso d'uso DatiErrati
  - `UC-EA-125.A04` → `UC-EA-139`: Nel caso in cui vi siano errori generici il sistema chiama il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- Il pagamento è stato effettuato
- Nel caso in cui vi sia un errore nell'inserimento dei dati o la disponibilità economica non è sufficiente a coprire il pagamento il Sistema chiama il caso d'uso PagamentoNonRiuscito
- Il Cittadino clicca sul bottone relativo alla contestazione di una determinata multa,in questo caso il Sistema chiama il caso d'uso ContestaMulta
- Nel caso in cui vi siano errori nei dati inseriti dal cittadino il sistema chiama il caso d'uso DatiErrati
- Nel caso in cui vi siano errori generici il sistema chiama il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti
