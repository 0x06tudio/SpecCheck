# UC-EA-047 — AssistenzaAlloggiativi

- **ID artefatto:** `EA47`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA47.txt` (`sha256: f9a4993e5b7b...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_UTENTE([ACT-UTENTE])
  ACT_UFFICIO_SERVIZI_SOCIALI([ACT-UFFICIO-SERVIZI-SOCIALI])
  subgraph SYS["eANCI"]
    UC_EA_047(UC-EA-047<br/>AssistenzaAlloggiativi)
    UC_EA_138(UC-EA-138)
    UC_EA_139(UC-EA-139)
  end
  ACT_UTENTE --> UC_EA_047
  ACT_UFFICIO_SERVIZI_SOCIALI --> UC_EA_047
  UC_EA_047 -.->|include| UC_EA_138
  UC_EA_047 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-UTENTE`
- **Secondari:** `ACT-UFFICIO-SERVIZI-SOCIALI`
- **Sistema:** `eANCI`

## Precondizioni

- L'utente ha effettuato la login con successo e ha selezionato la funzionalità Assistenza Sociale.

## Flusso principale

1. **[ACT-UTENTE]** L'utente seleziona la funzionalità Assistenza Sociale selezionando “Richiesta assistenza alloggiativi (sfratti)”
2. **[SISTEMA]** Il sistema mostra il form per l'inserimento dei dati del richiedente e del destinatario (se diversi).
3. **[ACT-UTENTE]** L'utente inserisce i propri dati e quelli del destinatario (se il destinatario è una terza persona)se necessario specificando il rapporto con tale persona, inoltre specifica il nuovo domicilio. L'utente seleziona la documentazione allegata (verbale di sfratto esecutivo, il nuovo contratto di locazione registrato e il modello ISEE). Quindi sottomette il form.
4. **[SISTEMA]** Il sistema preleva i dati anagrafici del cittadino destinatario, e i dati riguardanti il nucleo familiare del Cittadino destinatario. La richiesta viene inviata all'ufficio dei Servizi Sociali ed all'utente viene notificato l'invio.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-138`, `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-047.A01` → `UC-EA-138`: Il sistema ha riscontrato un errore nella compilazione del form quindi chiama il caso d'uso DatiErrati
  - `UC-EA-047.A02` → `UC-EA-139`: Il sistema ha riscontrato un errore non previsto quindi chiama il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- Il sistema ha riscontrato un errore nella compilazione del form quindi chiama il caso d'uso DatiErrati
- L'utente ritorna alla schermata precedente
- Il sistema ha riscontrato un errore non previsto quindi chiama il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti
