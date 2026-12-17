---
description: Inizializza SpecCheck nel progetto corrente (configurazione .speccheck/ e regole in AGENTS.md).
---

Parametri forniti dall'utente: `$ARGUMENTS`

1. Se i percorsi di casi d'uso e requisiti non sono indicati, esplora la
   struttura del progetto, proponi i percorsi candidati e chiedi conferma.
2. Esegui il tool `speccheck_init` con i percorsi confermati (`use_cases`,
   `requirements`, eventualmente `docs` e `language`).
3. Se il tool segnala `E_ALREADY_INITIALIZED`, chiedi all'utente se vuole
   sovrascrivere la configurazione prima di ripetere con `force: true`.
4. Riporta i percorsi configurati e suggerisci `/speccheck-ingest`.
