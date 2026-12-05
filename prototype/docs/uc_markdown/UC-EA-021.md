# UC-EA-021 — RecuperoPasswordImpiegato

- **ID artefatto:** `EA21`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA21.txt` (`sha256: 0cd5080c9b53...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_IMPIEGATO([ACT-IMPIEGATO])
  subgraph SYS["eANCI"]
    UC_EA_021(UC-EA-021<br/>RecuperoPasswordImpiegato)
    UC_EA_138(UC-EA-138)
    UC_EA_139(UC-EA-139)
  end
  ACT_IMPIEGATO --> UC_EA_021
  UC_EA_021 -.->|include| UC_EA_138
  UC_EA_021 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-IMPIEGATO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- L'impiegato si è autenticato nel sistema.

## Flusso principale

1. **[ACT-IMPIEGATO]** L'impiegato ha dimenticato la password e preme il bottone recupero password.
2. **[SISTEMA]** Il sistema mostra la form per l'inserimento della matricola.
3. **[ACT-IMPIEGATO]** L'impiegato inserisce la propria matricola e preme il tasto di conferma.
4. **[SISTEMA]** Il sistema verifica i dati e invia la password all'indirizzo email dell'impiegato.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-138`, `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-021.A01` → `UC-EA-138`: Nel caso in cui l’impiegato inserisce una matricola non presente nel sistema, il sistema chiama il caso d’uso DatiErrati
  - `UC-EA-021.A02` → `UC-EA-139`: Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- Il sistema invia la password
- Nel caso in cui l’impiegato inserisce una matricola non presente nel sistema, il sistema chiama il caso d’uso DatiErrati
- Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti
