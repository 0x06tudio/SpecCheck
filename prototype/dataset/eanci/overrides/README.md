# Override manuali

Questa cartella contiene le correzioni **verificate a mano** dei casi d'uso che il
parser non riesce a estrarre. Non e' un posto dove "far passare" i test: ogni file
deve citare il testo sorgente e non inventare passi.

## Formato normalizzato

Un file per caso d'uso, nome `<artifact_id>.json` (es. `EA4.json`). Si possono
sovrascrivere solo i campi elencati in `speccheck/cli.py`:

- `main_flow`
- `preconditions`
- `postconditions`
- `quality_reqs`
- `includes`
- `alternatives`
- `actors`

Il campo `notes` riceve automaticamente la voce `override manuale: <file>`.
I valori devono rispettare la forma usata nei record normalizzati:

- `actors`: oggetto con `primary` e `secondary` (liste di ID attore) e `system`
  (nome del sistema).
- `preconditions` e `postconditions`: liste di stringhe.
- `main_flow`: lista di oggetti `{ "step": intero, "subject": stringa o null,
  "action": stringa }`.
- `quality_reqs`: lista di oggetti `{ "id", "subject", "constraint", "checks" }`;
  `checks` è una lista di verifiche ammesse dallo schema.
- `includes`: lista di ID caso d'uso, ad esempio `"UC-EA-131"`.
- `alternatives`: lista di oggetti `{ "id", "step", "condition", "outcome" }`.

Consultare `speccheck/schema/uc.schema.json` per i vincoli completi. Applicare la
regola dell'**override minimale**: includere solo i campi che il parser ha
estratto in modo errato o mancante, lasciando invariato tutto il resto. In
particolare, non copiare nel file campi già corretti.

## Procedura

1. Leggere il testo convertito in `dataset/eanci/raw/<artifact_id>.txt`.
2. Ricostruire i passi nell'ordine narrativo, mantenendo le parole originali.
3. Scrivere il JSON con `step`, `subject` e `action`.
4. Eseguire `normalize --allow-incomplete` e verificare che il caso d'uso sparisca
   da `manual_review.json`.
5. Eseguire `validate` su `uc_valid.jsonl`: 0 errori e verificare lo schema.

## Esempio verificato

`dataset/eanci/overrides_examples/EA4.json` corregge `CancellazioneCittadino`
(EA4): il testo sorgente ha i numeri 1, 3, 2, 4 separati dalle frasi. Il passo 2
contiene due azioni con soggetti diversi e viene split in 2 e 3. Copiandolo in
questa cartella, `normalize` passa da 16 a 15 errori.

L'esempio e' una **traccia di lavoro**, non un gold: va rivisto contro il testo
originale prima del merge.
