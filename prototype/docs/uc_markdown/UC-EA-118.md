# UC-EA-118 — CalcolaImporto

- **ID artefatto:** `EA118`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA118.txt` (`sha256: ebe4f6c9f949...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_118(UC-EA-118<br/>CalcolaImporto)
    UC_EA_119(UC-EA-119)
    UC_EA_138(UC-EA-138)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_118
  UC_EA_118 -.->|include| UC_EA_119
  UC_EA_118 -.->|include| UC_EA_138
  UC_EA_118 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il Cittadino deve essere connesso al sistema.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino preme il pulsante relativo alla funzione del calcolo delle imposte.
2. **[SISTEMA]** Il Sistema presenta la lista delle tasse e delle imposte per cui è possibile calcolare l'importo.
3. **[ACT-CITTADINO]** Il Cittadino seleziona l'imposta di interesse.
4. **[SISTEMA]** Il Sistema mostra un form da compilare per il calcolo.
5. **[ACT-CITTADINO]** Il Cittadino inserisce i dati necessari.
6. **[SISTEMA]** Il Sistema verifica la correttezza dei dati,computa l'importo e lo mostra al Cittadino.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-119`, `UC-EA-138`, `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-118.A01` → `UC-EA-119`: Nel caso in cui vi sia un errore nell'inserimento dei dati oppure non è possibile calcolare l'importo il Sistema chiama il caso d'uso CalcolaImportoNonRiuscito
  - `UC-EA-118.A02` → `UC-EA-138`: Nel caso in cui vi siano errori nei dati inseriti dal cittadino il sistema chiama il caso d'uso DatiErrati
  - `UC-EA-118.A03` → `UC-EA-139`: Nel caso in cui vi siano errori generici il sistema chiama il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- Il Cittadino riceve le informazioni di interesse
- Nel caso in cui vi sia un errore nell'inserimento dei dati oppure non è possibile calcolare l'importo il Sistema chiama il caso d'uso CalcolaImportoNonRiuscito
- Nel caso in cui vi siano errori nei dati inseriti dal cittadino il sistema chiama il caso d'uso DatiErrati
- Nel caso in cui vi siano errori generici il sistema chiama il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti
