# UC-EA-112 — SanitarioAntropico

- **ID artefatto:** `EA112`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA112.txt` (`sha256: 1eb984f84b16...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_112(UC-EA-112<br/>SanitarioAntropico)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_112
  UC_EA_112 -.->|extend| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il Cittadino è autenticato nel sistema comunale
- Il Cittadino ha avuto accesso al sistema comunale.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino accede alla schermata desiderata dall'elenco dei rischi ambientali che è accanto ad ogni descrizione di questi ultimi.
2. **[SISTEMA]** Il sistema risponde alla richiesta del Cittadino fornendogli una dettagliata spiegazioni di cosa significhi questo caso d'uso in termini pratici, e distribuendogli consigli e procedure standard in caso di pericoli.

## Relazioni e Flussi alternativi

- **Include:** nessuna
- **Estende:** `UC-EA-139`
- **Alternative:**
  - `UC-EA-112.A01` → `UC-EA-139`: Il Cittadino non riesce a visualizzare la schermata descrittiva, perciò verrà esteso il caso d'uso ServizioNonDisponibile, che gestisce i casi di failure tecniche.

## Postcondizioni

- Il Cittadino è soddisfatto delle informazioni fornitegli
- Il Cittadino non riesce a visualizzare la schermata descrittiva, perciò verrà esteso il caso d'uso ServizioNonDisponibile, che gestisce i casi di failure tecniche.

## Requisiti di qualità

- `QR-01` `[performance]`: Il sistema risponderà all'esigenza del Cittadino rispondendo con la pagina descrittiva nell'ordine dei centesimi di secondo,OR Se il Cittadino non può visualizzare la schermata, la risposta da parte del sistema aumenta, nell'ordine dei secondi.
