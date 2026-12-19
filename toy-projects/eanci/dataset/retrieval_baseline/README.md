# Baseline di retrieval UC → codice

`baseline.json` contiene il risultato di un retrieval lessicale BM25
(`k1 = 1.5`, `b = 0.75`) che, per ognuno dei 39 casi d'uso eANCI con link gold,
classifica le 55 classi Java e ne guarda le prime `k = 5`:

| Campo | Significato | Valore |
| :--- | :--- | ---: |
| `evaluated_uc` | casi d'uso valutati | 39 |
| `precision_at_k` | quota di classi corrette tra le prime 5 (media) | 0.5641 |
| `recall_at_k` | quota delle classi gold trovate tra le prime 5 (media) | 0.2204 |
| `mrr` | media dell'inverso della posizione della prima classe corretta | 0.7128 |
| `hit_at_1` | casi d'uso con la prima classe corretta | 0.5897 |
| `hit_at_k` | casi d'uso con almeno una classe corretta tra le prime 5 | 0.8974 |

È il punto di partenza lessicale per il collegamento requisiti → codice
dell'MVP. La scrive il passo `bench` del convertitore
(`python toy-projects/eanci/converter bench --eanci /percorso/eANCI`).
