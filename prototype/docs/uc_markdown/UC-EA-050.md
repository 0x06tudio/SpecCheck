# UC-EA-050 — AssistenzaRagazzeMadriMinori

- **ID artefatto:** `EA50`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA50.txt` (`sha256: e16742974ced...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_UTENTE([ACT-UTENTE])
  ACT_UFFICIO_SERVIZI_SOCIALI([ACT-UFFICIO-SERVIZI-SOCIALI])
  subgraph SYS["eANCI"]
    UC_EA_050(UC-EA-050<br/>AssistenzaRagazzeMadriMinori)
    UC_EA_138(UC-EA-138)
    UC_EA_139(UC-EA-139)
  end
  ACT_UTENTE --> UC_EA_050
  ACT_UFFICIO_SERVIZI_SOCIALI --> UC_EA_050
  UC_EA_050 -.->|include| UC_EA_138
  UC_EA_050 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-UTENTE`
- **Secondari:** `ACT-UFFICIO-SERVIZI-SOCIALI`
- **Sistema:** `eANCI`

## Precondizioni

- L'utente ha effettuato la login con successo e ha selezionato la funzionalità Assistenza Sociale.

## Flusso principale

1. **[ACT-UTENTE]** L'utente seleziona la funzionalità Assistenza Sociale selezionando “Richiesta assistenza a ragazze madri e minori in difficoltà”
2. **[SISTEMA]** Il sistema mostra il form per l'inserimento dei dati del richiedente e del destinatario.
3. **[ACT-UTENTE]** L'utente inserisce i propri dati e quelli del destinatario della richiesta (se stesso, altra persona) se necessario specificando il rapporto con tale persona. Inoltre specifica una eventuale data di appuntamento con gli Assistenti Sociali. Quindi sottomette il form.
4. **[SISTEMA]** Il sistema preleva dal sistema i dati anagrafici del cittadino destinatario, e i dati riguardanti il nucleo familiare del Cittadino destinatario. La richiesta viene inviata all'ufficio dei Servizi Sociali ed al l'utente viene notificato l'invio.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-138`, `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-050.A01` → `UC-EA-138`: Il sistema ha riscontrato un errore nella compilazione del form quindi chiama il caso d'uso DatiErrati
  - `UC-EA-050.A02` → `UC-EA-139`: Il sistema ha riscontrato un errore non previsto quindi chiama il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- Il sistema ha riscontrato un errore nella compilazione del form quindi chiama il caso d'uso DatiErrati
- L'utente ritorna alla schermata precedente
- Il sistema ha riscontrato un errore non previsto quindi chiama il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti
