# UC-EA-005 — CancellazioneImpiegato

- **ID artefatto:** `EA5`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA5.txt` (`sha256: b64d0687a651...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_AMMINISTRATORE([ACT-AMMINISTRATORE])
  subgraph SYS["eANCI"]
    UC_EA_005(UC-EA-005<br/>CancellazioneImpiegato)
    UC_EA_024(UC-EA-024)
    UC_EA_139(UC-EA-139)
  end
  ACT_AMMINISTRATORE --> UC_EA_005
  UC_EA_005 -.->|include| UC_EA_024
  UC_EA_005 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-AMMINISTRATORE`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- L'amministratore si è autenticato nel sistema.
- Questo caso d’uso include RicercaImpiegato e si verifica quando l'amministratore vuole cancellare un impiegato.

## Flusso principale

1. **[ACT-AMMINISTRATORE]** L'amministratore preme il pulsante di cancellazione impiegato.
2. **[SISTEMA]** Il sistema chiede all'amministratore una conferma.
3. **[ACT-AMMINISTRATORE]** L'amministratore conferma l'operazione.
4. **[SISTEMA]** Il sistema cancella l' impiegato.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-024`, `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-005.A01` → `UC-EA-139`: Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- L'amministratore non conferma l'operazione
- Il sistema cancella l' impiegato
- Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- `QR-01` `[existence, length]`: La stringa matricola è presente nel sistema, è formata solo da caratteri numerici ed ha lunghezza di 6 caratteri.
- `QR-02` `[existence, length]`: La stringa nome deve essere presente nel sistema ed associata al cognome, può contenere caratteri [ a..z A..Z ' àéèìòù ] e deve avere una lunghezza massima di 30 caratteri.
- `QR-03` `[existence, length]`: La stringa cognome deve essere presente nel sistema ed associata al nome, può contenere caratteri [ a..z A..Z ' àéèìòù ] e deve avere una lunghezza massima di 30 caratteri.
