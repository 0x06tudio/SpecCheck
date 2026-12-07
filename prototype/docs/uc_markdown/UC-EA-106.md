# UC-EA-106 — MonitoraggioIdro-pluviometrico

- **ID artefatto:** `EA106`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA106.txt` (`sha256: f49c2cc29767...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_106(UC-EA-106<br/>MonitoraggioIdro-pluviometrico)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_106
  UC_EA_106 -.->|extend| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il Cittadino è autenticato nel sistema comunale
- Il Cittadino ha avuto accesso al sistema comunale.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino accede a questa schermata in quanto vuole soddisfare la sua curiosità nel conoscere la situazione monitorata dalla Protezione Civile delle acque comunali
2. **[SISTEMA]** Il sistema risponde con una schermata dove permette di visualizzare informazioni circa le modalità del monitoraggio delle acque comunali, la situazione batteriologica e l'aggiornamento delle ultime analisi effettuate sui campioni prelevati.

## Relazioni e Flussi alternativi

- **Include:** nessuna
- **Estende:** `UC-EA-139`
- **Alternative:**
  - `UC-EA-106.A01` → `UC-EA-139`: Il Cittadino non riesce a visualizzare la pagine che ha richiesto, e viene esteso il caso d'uso SerivizioNonDisponibile che gestisce i casi di failure tecniche.

## Postcondizioni

- Il Cittadino è soddisfatto delle informazioni ricevute dalla scheda che gli è stata proposta
- Il Cittadino non riesce a visualizzare la pagine che ha richiesto, e viene esteso il caso d'uso SerivizioNonDisponibile che gestisce i casi di failure tecniche.

## Requisiti di qualità

- `QR-01` `[performance]`: Il tempo di risposta del sistema è nell'ordine dei centesimi di secondo se visualizza correttamente la scheda.
- `QR-02` `[performance]`: Il tempo di risposta aumenta, e rientra nei termini di secondi, da un minimo di 3 ad un massimo di 7.

## Note di normalizzazione

- relazione risolta da mappa manuale: SerivizioNonDisponibile
