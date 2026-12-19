# UC-EA-057 — RilascioParcheggioDisabili

- **ID artefatto:** `EA57`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA57.txt` (`sha256: ca9df12d5e77...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_UTENTE([ACT-UTENTE])
  ACT_COMANDO_VIGILI_URBANI([ACT-COMANDO-VIGILI-URBANI])
  subgraph SYS["eANCI"]
    UC_EA_057(UC-EA-057<br/>RilascioParcheggioDisabili)
    UC_EA_138(UC-EA-138)
    UC_EA_139(UC-EA-139)
  end
  ACT_UTENTE --> UC_EA_057
  ACT_COMANDO_VIGILI_URBANI --> UC_EA_057
  UC_EA_057 -.->|include| UC_EA_138
  UC_EA_057 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-UTENTE`
- **Secondari:** `ACT-COMANDO-VIGILI-URBANI`
- **Sistema:** `eANCI`

## Precondizioni

- L'utente ha effettuato la login con successo e ha selezionato la funzionalità Assistenza Sociale.

## Flusso principale

1. **[ACT-UTENTE]** L'utente seleziona la funzionalità Assistenza Sociale selezionando “Rilascio Parcheggio Disabili”.
2. **[SISTEMA]** Il sistema mostra il form per l'inserimento dei dati del richiedente e del destinatario (se diversi).
3. **[ACT-UTENTE]** L'utente inserisce i dati anagrafici del richiedente e quelli del destinatario (se diverso) se necessario specificando il rapporto con tale persona. Inoltre viene specificato il tipo di documentazione allegata al comando dei vigili urbani (certificato medico-legale rilasciato dalla commissione ASL). Quindi sottomette il form.
4. **[SISTEMA]** Il sistema preleva i dati anagrafici del cittadino destinatario. La richiesta viene inviata al comando dei vigili urbani ed all'utente viene notificato l'invio.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-138`, `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-057.A01` → `UC-EA-138`: Il sistema ha riscontrato un errore nella compilazione del form quindi chiama il caso d'uso DatiErrati
  - `UC-EA-057.A02` → `UC-EA-139`: Il sistema ha riscontrato un errore non previsto quindi chiama il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- Il sistema ha riscontrato un errore nella compilazione del form quindi chiama il caso d'uso DatiErrati
- L'utente ritorna alla schermata precedente
- Il sistema ha riscontrato un errore non previsto quindi chiama il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti
