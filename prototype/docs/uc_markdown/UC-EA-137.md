# UC-EA-137 — ConsultazioneHelpOn-Line

- **ID artefatto:** `EA137`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA137.txt` (`sha256: 9c75742cc60a...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_137(UC-EA-137<br/>ConsultazioneHelpOn-Line)
  end
  ACT_CITTADINO --> UC_EA_137
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il cittadino ha effettuato l'accesso al sistema.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino entra nella sezione dedicata all'help on-line.
2. **[SISTEMA]** Il sistema presenta una schermata contenente la lista delle funzionalità.
3. **[ACT-CITTADINO]** Il cittadino accede alle informazioni di help cliccando sul collegamento relativo alla funzionalità di cui vuole ricevere.
4. **[SISTEMA]** Il sistema presenta le informazioni di aiuto, spiegando le modalità e le azioni da eseguire per la specifica funzionalità.

## Relazioni e Flussi alternativi

- **Include:** nessuna
- **Estende:** nessuna
- **Alternative:** nessuna

## Postcondizioni

- Il cittadino ha accesso alle informazioni relative ad una particolare funzionalita

## Requisiti di qualità

- Non previsti
