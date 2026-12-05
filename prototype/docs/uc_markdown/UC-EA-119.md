# UC-EA-119 — CalcolaImportoNonRiuscito

- **ID artefatto:** `EA119`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA119.txt` (`sha256: c06a9569723a...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_119(UC-EA-119<br/>CalcolaImportoNonRiuscito)
    UC_EA_118(UC-EA-118)
  end
  ACT_CITTADINO --> UC_EA_119
  UC_EA_119 -.->|extend| UC_EA_118
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Questo caso d'uso estende CalcolaImporto ed è invocato quando il Cittadino inserisce dei dati errati
- si è verificato un errore nel calcolo dell'importo.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino preme il pulsante relativo alla funzione del calcolo delle imposte.
2. **[SISTEMA]** Il Sistema presenta la lista delle tasse e delle imposte per cui è possibile calcolare l'importo.
3. **[ACT-CITTADINO]** Il Cittadino seleziona l'imposta di interesse.
4. **[SISTEMA]** Il Sistema mostra un form da compilare per il calcolo.
5. **[ACT-CITTADINO]** Il Cittadino inserisce i dati necessari.
6. **[SISTEMA]** Il Sistema verifica la correttezza dei dati ma non riesce ad effettuare il calcolo, notificando all'utente il motivo del fallimento.

## Relazioni e Flussi alternativi

- **Include:** nessuna
- **Estende:** `UC-EA-118`
- **Alternative:** nessuna

## Postcondizioni

- Il Sistema notifica l'errore e ripresenta il form al Cittadino.

## Requisiti di qualità

- Non previsti
