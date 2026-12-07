# UC-EA-123 — IRPEF

- **ID artefatto:** `EA123`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA123.txt` (`sha256: a10d86153c15...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_123(UC-EA-123<br/>IRPEF)
    UC_EA_126(UC-EA-126)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_123
  UC_EA_123 -.->|include| UC_EA_126
  UC_EA_123 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il Cittadino si è autenticato nel sistema.

## Flusso principale

1. **[ACT-CITTADINO]** II Cittadino clicca sul pulsante per accedere all'area Pagamento Online delle tasse.
2. **[SISTEMA]** Il Sistema visualizza la lista delle tasse che possono essere pagate online.
3. **[ACT-CITTADINO]** Il Cittadino seleziona la sezione dedicata all'Imposta sul Reddito delle Persone Fisiche e al relativo pagamento.
4. **[SISTEMA]** Il Sistema redirige il Cittadino verso la sezione necessaria, mostrando il form della relativa tassa e il relativo importo da pagare.
5. **[ACT-CITTADINO]** Il Cittadino conferma la correttezza delle informazioni, seleziona il metodo di pagamento preferito e avvia la transazione.
6. **[SISTEMA]** Il Sistema effettua la transazione e mostra un messaggio di avvenuto pagamento.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-126`, `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-123.A01` → `UC-EA-126`: Nel caso in cui la disponibilità economica non è sufficiente a coprire il pagamento o si verifica un errore nella transazione il Sistema chiama il caso d'uso PagamentoNonRiuscito
  - `UC-EA-123.A02` → `UC-EA-139`: Nel caso in cui sorgano ulteriori problemi generici il Sistema chiama il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- Il pagamento è stato effettuato
- Nel caso in cui la disponibilità economica non è sufficiente a coprire il pagamento o si verifica un errore nella transazione il Sistema chiama il caso d'uso PagamentoNonRiuscito
- Nel caso in cui sorgano ulteriori problemi generici il Sistema chiama il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti
