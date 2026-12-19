# UC-EA-104 — GestioneModifiche

- **ID artefatto:** `EA104`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA104.txt` (`sha256: 51621494db0a...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_IMPIEGATO([ACT-IMPIEGATO])
  subgraph SYS["eANCI"]
    UC_EA_104(UC-EA-104<br/>GestioneModifiche)
    UC_EA_095(UC-EA-095)
    UC_EA_093(UC-EA-093)
    UC_EA_094(UC-EA-094)
    UC_EA_139(UC-EA-139)
  end
  ACT_IMPIEGATO --> UC_EA_104
  UC_EA_104 -.->|include| UC_EA_095
  UC_EA_104 -.->|include| UC_EA_093
  UC_EA_104 -.->|include| UC_EA_094
  UC_EA_104 -.->|extend| UC_EA_139
```

## Attori

- **Principali:** `ACT-IMPIEGATO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- L'impiegato si è autenticato nel sistema comunale.

## Flusso principale

1. **[ACT-IMPIEGATO]** L'impiegato dopo essersi autenticato nel sistema accede alla funzionalità Protezione Civile per modificare i relativi form.
2. **[SISTEMA]** Il sistema risponde a tale esigenza con la possibilità di visualizzare una schermata con i casi d'uso AggiornaCondizioniAtmosferiche, AggiornaAnalisiAmbientali, AggiornaBandieConcorsi.
3. **[ACT-IMPIEGATO]** L' impiegato seleziona la funzionalità da modificare.
4. **[SISTEMA]** Il sistema risponde all'esigenza dell'impiegato con il form di modifica richiesto.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-095`, `UC-EA-093`, `UC-EA-094`
- **Estende:** `UC-EA-139`
- **Alternative:**
  - `UC-EA-104.A01` → `UC-EA-139`: L'impiegato non riesce a visualizzare la pagina relativa al form di modifica richiesto e pertanto verrà esteso il caso d'uso ServizioNonDisponibile, che gestisce i casi di failure tecniche.

## Postcondizioni

- L'impiegato ha sottomesso in modo corretto il form
- L'impiegato non riesce a visualizzare la pagina relativa al form di modifica richiesto e pertanto verrà esteso il caso d'uso ServizioNonDisponibile, che gestisce i casi di failure tecniche.

## Requisiti di qualità

- Non previsti

## Note di normalizzazione

- relazione risolta per maiuscole/minuscole: AggiornaBandieConcorsi -> AggiornaBandiEConcorsi
