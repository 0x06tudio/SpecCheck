# UC-EA-107 — MonitoraggioVulcanico

- **ID artefatto:** `EA107`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA107.txt` (`sha256: d15612b3ce42...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_107(UC-EA-107<br/>MonitoraggioVulcanico)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_107
  UC_EA_107 -.->|extend| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il Cittadino è autenticato nel sistema comunale
- Il Cittadino ha avuto accesso al sistema comunale.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino accede a questa schermata in quanto ne vuole sapere di più circa il funzionamento effettivo di come la Protezione Civile svolge il monitoraggio dei vulcani presenti sul territorio comunale e nazionale, con una descrizione dettagliata delle tecnologie informatiche adottate.
2. **[SISTEMA]** Il sistema risponde alla richiesta con la visualizzazione di una scheda informativa nella quale viene descritto tutto ciò che la Protezione Civile fa per avere sotto controllo l'attività vulcanica

## Relazioni e Flussi alternativi

- **Include:** nessuna
- **Estende:** `UC-EA-139`
- **Alternative:**
  - `UC-EA-107.A01` → `UC-EA-139`: Il Cittadino non riesce a visualizzare correttamente la scheda informativa circa il monitoraggio dei vulcani presenti sul territorio comunale e nazionale, perciò viene esteso il caso d'uso ServizioNonDisponibile, che gestisce i casi di failure tecniche.

## Postcondizioni

- Il Cittadino è soddisfatto delle informazioni che gli sono state fornite
- Il Cittadino non riesce a visualizzare correttamente la scheda informativa circa il monitoraggio dei vulcani presenti sul territorio comunale e nazionale, perciò viene esteso il caso d'uso ServizioNonDisponibile, che gestisce i casi di failure tecniche.

## Requisiti di qualità

- `QR-01` `[performance]`: Il tempo di risposta varia nell'ordine dei centesimi di secondo.
- `QR-02` `[performance]`: Ma se il Cittadino non visualizza correttamente la scheda informativa, allora i tempi possono variare nell'ordine dei secondi, da un minimo di 3 ad un massimo di 7
