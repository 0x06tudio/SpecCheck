# UC-EA-073 — InformazioniBiblioteche

- **ID artefatto:** `EA73`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA73.txt` (`sha256: f75c80b96991...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_073(UC-EA-073<br/>InformazioniBiblioteche)
  end
  ACT_CITTADINO --> UC_EA_073
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il cittadino ha effettuato l'accesso al sistema.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino richiede la visualizzazione dell'elenco delle biblioteche.
2. **[SISTEMA]** Il sistema permette di visualizzare l'elenco delle biblioteche.
3. **[ACT-CITTADINO]** Il cittadino sceglie la biblioteca.
4. **[SISTEMA]** Il sistema restituisce le informazioni riguardanti la biblioteca prescelta visualizzandone dati come: la localizzazione; le date e gli orari d'apertura; il link al sito della biblioteca.

## Relazioni e Flussi alternativi

- **Include:** nessuna
- **Estende:** nessuna
- **Alternative:** nessuna

## Postcondizioni

- Il cittadino ha visionato le informazioni della biblioteca
- Nel caso in cui il cittadino voglia visionare un libro verrà rimandato al sito della biblioteca.

## Requisiti di qualità

- Non previsti

## Note di normalizzazione

- override manuale: EA73.json
