# Correzioni manuali (override)

Correzioni **verificate a mano** dei casi d'uso che il convertitore non estrae
correttamente dal corpus (colonne sfasate nelle tabelle RTF, frasi corrotte).
Non servono a "far passare" i test: ogni correzione riporta il testo originale,
leggibile in `dataset/raw/<artifact_id>.txt` dopo il passo `ingest`, e non
inventa passi.

## Formato

Un file per caso d'uso, `<artifact_id>.json` (es. `EA4.json`), che può
sostituire i campi `main_flow`, `preconditions`, `postconditions`,
`quality_reqs`, `includes`, `extends`, `alternatives`, `actors`. Il campo
`notes` riceve la voce `override manuale: <file>`. Se cambiano `main_flow`,
`preconditions`, `postconditions` o `quality_reqs`, il convertitore ricalcola
`includes`, `extends` e `alternatives`, salvo override espliciti.

## Procedura

1. Leggere il testo convertito in `dataset/raw/<artifact_id>.txt`.
2. Ricostruire i passi nell'ordine narrativo, con le parole originali.
3. Scrivere il JSON con `step`, `subject` e `action`.
4. Dalla radice: `python toy-projects/eanci/converter all --eanci /percorso/eANCI`.
5. Eseguire `python -m pytest -q` e aggiornare in `tests/test_eanci_dataset.py`
   i numeri che cambiano, motivandolo nel commit.

## Le 33 correzioni attuali

- **16 UC con flusso non monotono o illeggibile:** `EA4`, `EA25`, `EA26`, `EA27`,
  `EA28`, `EA31`, `EA32`, `EA85`, `EA88`, `EA92`, `EA94`, `EA95`, `EA129`,
  `EA130`, `EA132`, `EA133`.
- **16 UC con passi fusi o saltati dalla tabella RTF (`S03`/`S05` vuoti):** `EA13`,
  `EA24`, `EA29`, `EA36`, `EA63`, `EA64`, `EA73`, `EA74`, `EA75`, `EA76`, `EA89`,
  `EA103`, `EA124`, `EA126`, `EA127`, `EA136`.
- **1 UC con postcondizione corrotta dalla tabella RTF:** `EA93`.
