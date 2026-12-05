# Benchmark Controllato eANCI (`dev`, seed 42)

Questa cartella completa il toy project `eANCI` con gli artefatti necessari a validare l'intera catena **Casi d'Uso → Requisiti → Codice** nel PoC di SpecCheck:

1. **`dev_requirements_clean.md`**: specifica dei requisiti in Markdown (stile propositivo, raggruppata per area funzionale `RF-DEV-*` / `RNF-DEV-*`) che copre fedelmente tutti i 12 UC del sottoinsieme `dev` (`split.json`), per testare il superamento dell'*abstraction gap* senza copie 1:1.
2. **`dev_requirements_anomalies.md`**: versione mutata della specifica sul set `dev` contenente anomalie controllate.
3. **`dev_anomalies_truth.json`**: *ground truth* annotata delle classi di esito attese (`COVERED`: 6, `PARTIAL`: 3, `CONTRADICTION`: 2, `MISSING`: 1, più `GOLD_PLATING`: 2 requisiti non tracciati) secondo la tassonomia dello studio tecnologico `Benchmark_SpecCheck`.
4. **`dev_code_truth.json`**: mappatura tra i 12 UC `dev` e le relative classi Java target (`EA140`–`EA194`) estratte da `answer_req_code.xml`, con pacchetti e nomi di classe reali risolti dai sorgenti `eANCI/cc/`.
