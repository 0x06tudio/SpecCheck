---
description: Acquisisce i casi d'uso (Mermaid, PlantUML, XMI, Markdown, immagini in via sperimentale) e controlla il modello.
---

Usa la skill `speccheck-ingest`.

Parametri forniti dall'utente: `$ARGUMENTS`

Esegui `speccheck_parse_artifacts` (con `input` se l'utente indica un percorso)
e poi `speccheck_lint`. Riporta casi d'uso acquisiti, modifiche rispetto
all'ultima acquisizione, file scartati, errori bloccanti e avvisi di sicurezza.
