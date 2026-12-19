# UC-EA-035 — RichiestaDiMatrimonio

- **ID artefatto:** `EA35`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA35.txt` (`sha256: 79f089049517...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  ACT_IMPIEGATO([ACT-IMPIEGATO])
  subgraph SYS["eANCI"]
    UC_EA_035(UC-EA-035<br/>RichiestaDiMatrimonio)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_035
  ACT_IMPIEGATO --> UC_EA_035
  UC_EA_035 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** `ACT-IMPIEGATO`
- **Sistema:** `eANCI`

## Precondizioni

- Il Cittadino si è autenticato nel sistema.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino preme sul bottone Richiesta di matrimonio.
2. **[SISTEMA]** Il sistema mostra al cittadino il form da compilare.
3. **[ACT-CITTADINO]** Il cittadino inserisce tutti i suoi dati, quelli del partner e preme il tasto di conferma.
4. **[SISTEMA]** Il sistema crea automaticamente il modulo da presentare con autocertificazione e stato di famiglia del cittadino richiedente e invia il modulo all'impiegato.
5. **[ACT-IMPIEGATO]** L'impiegato riceve la notifica e pubblica la richiesta di matrimonio.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-035.A01` → `UC-EA-139`: Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- Il Sistema crea il documento da consegnare all'ufficio competente
- Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti
