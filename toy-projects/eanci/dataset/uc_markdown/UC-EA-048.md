# UC-EA-048 — AssistenzaDomiciliare

- **ID artefatto:** `EA48`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA48.txt` (`sha256: e282eb17511b...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_UTENTE([ACT-UTENTE])
  ACT_UFFICIO_SERVIZI_SOCIALI([ACT-UFFICIO-SERVIZI-SOCIALI])
  subgraph SYS["eANCI"]
    UC_EA_048(UC-EA-048<br/>AssistenzaDomiciliare)
    UC_EA_138(UC-EA-138)
    UC_EA_139(UC-EA-139)
  end
  ACT_UTENTE --> UC_EA_048
  ACT_UFFICIO_SERVIZI_SOCIALI --> UC_EA_048
  UC_EA_048 -.->|include| UC_EA_138
  UC_EA_048 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-UTENTE`
- **Secondari:** `ACT-UFFICIO-SERVIZI-SOCIALI`
- **Sistema:** `eANCI`

## Precondizioni

- L'utente ha effettuato la login con successo e ha selezionato la funzionalità Assistenza Sociale.

## Flusso principale

1. **[ACT-UTENTE]** L'utente seleziona “Richiesta assistenza domiciliare anziani, minori, portatori di handicap”.
2. **[SISTEMA]** Il sistema mostra il form per l'inserimento dei dati del richiedente e del destinatario.
3. **[ACT-UTENTE]** L'utente inserisce i dati anagrafici del richiedente e se necessario inserisce i dati di una terza persona specificando il rapporto con tale persona.
4. **[SISTEMA]** Il sistema preleva i dati del cittadino richiedente , i dati anagrafici del cittadino destinatario (nel caso in cui il richiedente e il destinatario non fossero la stessa persona), e i dati riguardanti il nucleo familiare del Cittadino destinatario.
5. **[ACT-UTENTE]** L'utente specifica le condizioni psico- fisiche del destinatario specificando i documenti allegati (certificato invalidità rilasciato dalla commissione ASL e/o scheda sanitaria del medico curante e/o certificato dell'ente erogatore della pensione,modello ISEE) specificando in ultimo una eventuale data di appuntamento con gli assistenti sociali. Quindi sottomette il form.
6. **[SISTEMA]** Il sistema preleva i dati riguardanti eventuali servizi socio-assistenziali di cui il destinatario già usufruisce. Quindi inoltra la richiesta all'ufficio dei Servizi Sociali e avvisa il Cittadino della avvenuta richiesta.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-138`, `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-048.A01` → `UC-EA-138`: Il sistema ha riscontrato un errore nella compilazione del form quindi chiama il caso d'uso DatiErrati
  - `UC-EA-048.A02` → `UC-EA-139`: Il sistema ha riscontrato un errore non previsto quindi chiama il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- Il sistema ha riscontrato un errore nella compilazione del form quindi chiama il caso d'uso DatiErrati
- L'utente ritorna alla schermata precedente
- Il sistema ha riscontrato un errore non previsto quindi chiama il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti
