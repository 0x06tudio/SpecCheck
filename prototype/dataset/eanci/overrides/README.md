# Override manuali

Questa cartella contiene le correzioni **verificate a mano** dei casi d'uso che il
parser automatico non riesce a estrarre correttamente (ad es. ordine sfasato delle
colonne nelle tabelle RTF originali o frasi corrotte). Non e' un posto dove
"far passare" i test: ogni file deve citare il testo sorgente in
`dataset/eanci/raw/<artifact_id>.txt` e non inventare passi.

## Formato

Un file per caso d'uso, nome `<artifact_id>.json` (es. `EA4.json`). Si possono
sovrascrivere i campi elencati in `speccheck/cli.py`:

- `main_flow`
- `preconditions`
- `postconditions`
- `quality_reqs`
- `includes`
- `extends`
- `alternatives`
- `actors`

Il campo `notes` riceve automaticamente la voce `override manuale: <file>`. Se
vengono sovrascritti `main_flow`, `preconditions`, `postconditions` o
`quality_reqs`, `cli.py` ricalcola automaticamente `includes`, `extends` e
`alternatives` (salvo override espliciti di questi ultimi).

## Procedura

1. Leggere il testo convertito in `dataset/eanci/raw/<artifact_id>.txt`.
2. Ricostruire i passi nell'ordine narrativo, mantenendo le parole originali.
3. Scrivere il JSON con `step`, `subject` e `action`.
4. Eseguire `python -m speccheck.cli all --eanci ..\eANCI` da `prototype/`.
5. Eseguire `..\.venv-prototype\Scripts\python.exe scripts\check.py` e `pytest`.

## Stato attuale (33 override verificati)

- **16 UC con flusso originariamente non monotono o illeggibile:** `EA4`, `EA25`,
  `EA26`, `EA27`, `EA28`, `EA31`, `EA32`, `EA85`, `EA88`, `EA92`, `EA94`, `EA95`,
  `EA129`, `EA130`, `EA132`, `EA133`.
- **16 UC con passi fusi/saltati da tabella RTF (`S03`/`S05` vuoti):** `EA13`,
  `EA24`, `EA29`, `EA36`, `EA63`, `EA64`, `EA73`, `EA74`, `EA75`, `EA76`, `EA89`,
  `EA103`, `EA124`, `EA126`, `EA127`, `EA136`.
- **1 UC con postcondizione corrotta da tabella RTF:** `EA93`.
