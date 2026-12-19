# UC-EA-122 — IPPA

- **ID artefatto:** `EA122`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA122.txt` (`sha256: 7ec4992132d1...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_122(UC-EA-122<br/>IPPA)
    UC_EA_126(UC-EA-126)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_122
  UC_EA_122 -.->|include| UC_EA_126
  UC_EA_122 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il Cittadino ha effettuato il login. Il Cittadino ha effettuato la richiesta per il servizio specifico La richiesta del servizio è stata accettata.

## Flusso principale

1. **[ACT-CITTADINO]** II Cittadino clicca sul pulsante per accedere all'area Pagamento Online delle tasse.
2. **[SISTEMA]** Il Sistema visualizza la lista delle tasse che possono essere pagate online.
3. **[ACT-CITTADINO]** Il Cittadino seleziona la sezione dedicata all' Imposta sulla Pubblicità e le Pubbliche Affissioni e al relativo pagamento ed inserisce il codice della pratica.
4. **[SISTEMA]** Il Sistema redirige il Cittadino verso la sezione necessaria, mostrando il form della relativa tassa e il relativo importo da pagare.
5. **[ACT-CITTADINO]** Il Cittadino conferma la correttezza delle informazioni, seleziona il metodo di pagamento preferito e avvia la transazione.
6. **[SISTEMA]** Il Sistema effettua la transazione e mostra un messaggio di avvenuto pagamento.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-126`, `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-122.A01` → `UC-EA-126`: Nel caso in cui la disponibilità economica non è sufficiente a coprire il pagamento o si verifica un errore nella transazione il Sistema chiama il caso d'uso PagamentoNonRiuscito
  - `UC-EA-122.A02` → `UC-EA-139`: Nel caso in cui vi siano errori di tipo generale il sistema chiama il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- Il pagamento è stato effettuato
- Nel caso in cui la disponibilità economica non è sufficiente a coprire il pagamento o si verifica un errore nella transazione il Sistema chiama il caso d'uso PagamentoNonRiuscito
- Nel caso in cui vi siano errori di tipo generale il sistema chiama il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti
