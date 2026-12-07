# UC-EA-051 — AssistenzaResidenziale

- **ID artefatto:** `EA51`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA51.txt` (`sha256: c0796c77155a...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_UTENTE([ACT-UTENTE])
  ACT_ASL([ACT-ASL])
  subgraph SYS["eANCI"]
    UC_EA_051(UC-EA-051<br/>AssistenzaResidenziale)
    UC_EA_138(UC-EA-138)
    UC_EA_139(UC-EA-139)
  end
  ACT_UTENTE --> UC_EA_051
  ACT_ASL --> UC_EA_051
  UC_EA_051 -.->|include| UC_EA_138
  UC_EA_051 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-UTENTE`
- **Secondari:** `ACT-ASL`
- **Sistema:** `eANCI`

## Precondizioni

- L'utente ha effettuato la login con successo e ha selezionato la funzionalità Assistenza Sociale.

## Flusso principale

1. **[ACT-UTENTE]** L'utente seleziona “Richiesta assistenza residenziale e semi-residenziale”.
2. **[SISTEMA]** Il sistema mostra il form per l'inserimento dei dati del richiedente e del destinatario.
3. **[ACT-UTENTE]** L'utente inserisce i propri dati e se necessario inserisce i dati di una terza persona specificando il rapporto con tale persona.
4. **[SISTEMA]** Il sistema preleva i dati anagrafici del richiedente, del cittadino destinatario (se il destinatario è una terza persona) e i dati riguardanti il nucleo familiare del Cittadino destinatario.
5. **[ACT-UTENTE]** L'utente specifica le condizioni psico- fisiche del destinatario, le motivazioni della richiesta, il tipo di servizio richiesto, le ore richieste. Quindi sottomette il form.
6. **[SISTEMA]** Il sistema inoltra la richiesta all'ASL competente e avvisa l'utente della avvenuta richiesta.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-138`, `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-051.A01` → `UC-EA-138`: Il sistema ha riscontrato un errore nella compilazione del form quindi chiama il caso d'uso DatiErrati
  - `UC-EA-051.A02` → `UC-EA-139`: Il sistema ha riscontrato un errore non previsto quindi chiama il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- Il sistema ha riscontrato un errore nella compilazione del form quindi chiama il caso d'uso DatiErrati
- L'utente ritorna alla schermata precedente
- Il sistema ha riscontrato un errore non previsto quindi chiama il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti
