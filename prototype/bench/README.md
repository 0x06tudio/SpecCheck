# Baseline BM25

`baseline.json` registra il risultato del retrieval lessicale BM25 sui link
gold eANCI. La configurazione è `k1=1.5`, `b=0.75`, `k=5`; sono valutati i 39
casi d'uso sorgente presenti nei link.

| Metrica | Valore |
| --- | ---: |
| P@5 | 0.5641 |
| R@5 | 0.2204 |
| MRR | 0.7128 |
| Hit@1 | 0.5897 |
| Hit@5 | 0.8974 |

Rigenerare da `prototype/`, dopo aver impostato `EANCI_PATH` sulla copia
autorizzata dei dati originali:

```powershell
python -m speccheck.datasets.eanci bench --eanci "$env:EANCI_PATH"
```

Questi valori misurano il retrieval (P@5/R@5/MRR/Hit), non la classificazione
di anomalie (Precision/Recall/F1). Sono un lower bound lessicale, non un
requisito del capitolato. La baseline va interpretata insieme alla copertura
parziale dei link gold; non è una valutazione semantica UC↔requisiti o
requisiti↔codice.