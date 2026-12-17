---
description: Verifica la tracciabilità casi d'uso → requisiti del progetto corrente e mostra la dashboard delle discrepanze SpecCheck.
---

Usa la skill `speccheck-uc-req`.

Parametri forniti dall'utente: `$ARGUMENTS`

- Se l'utente indica percorsi (casi d'uso, schede, requisiti, report HTML),
  passali al tool `speccheck_uc_req` (`input`, `docs`, `requirements`, `html`).
- Altrimenti usa i default di `.speccheck/config.json`; se la configurazione
  non esiste, chiedi i percorsi e proponi `/speccheck-init`.

Restituisci integralmente la dashboard prodotta dal tool, poi riassumi i punti
critici per gravità (`CONTRADICTION`, `MISSING`, `PARTIAL`, `GOLD_PLATING`,
`DANGLING_TRACE`) citando gli obblighi coinvolti. Non modificare alcun file.
