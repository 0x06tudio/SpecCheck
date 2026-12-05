# UC-EA-126 — PagamentoNonRiuscito

- **ID artefatto:** `EA126`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA126.txt` (`sha256: 732f27b3ea42...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_126(UC-EA-126<br/>PagamentoNonRiuscito)
    UC_EA_121(UC-EA-121)
    UC_EA_123(UC-EA-123)
    UC_EA_134(UC-EA-134)
    UC_EA_135(UC-EA-135)
    UC_EA_122(UC-EA-122)
    UC_EA_125(UC-EA-125)
  end
  ACT_CITTADINO --> UC_EA_126
  UC_EA_126 -.->|extend| UC_EA_121
  UC_EA_126 -.->|extend| UC_EA_123
  UC_EA_126 -.->|extend| UC_EA_134
  UC_EA_126 -.->|extend| UC_EA_135
  UC_EA_126 -.->|extend| UC_EA_122
  UC_EA_126 -.->|extend| UC_EA_125
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Questo caso d'uso estende ICI,IRPEF,TIA,TOSAP,IPPA e PagamentoMulta ed è invocato quando si verificano errori dovuti al metodo di pagamento.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino clicca sul pulsante per accedere all'area Pagamento Online delle tasse o delle multe.
2. **[SISTEMA]** Il Sistema visualizza la lista delle tasse/ multe che possono essere pagate online.
3. **[ACT-CITTADINO]** Il Cittadino seleziona la tassa/multa di interesse
4. **[SISTEMA]** Il Sistema redirige il Cittadino verso la sezione necessaria, mostrando il form al cittadino.
5. **[ACT-CITTADINO]** Il Cittadino avvia la transazione.
6. **[SISTEMA]** Il Sistema non consente la transazione poiché si sono verificati problemi con il metodo di pagamento selezionato.

## Relazioni e Flussi alternativi

- **Include:** nessuna
- **Estende:** `UC-EA-121`, `UC-EA-123`, `UC-EA-134`, `UC-EA-135`, `UC-EA-122`, `UC-EA-125`
- **Alternative:** nessuna

## Postcondizioni

- Il Sistema notifica l'errore e mostra nuovamente il form da compilare.

## Requisiti di qualità

- Non previsti

## Note di normalizzazione

- relazione risolta da mappa manuale: PagamentoMulta
- override manuale: EA126.json
