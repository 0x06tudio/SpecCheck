# UC-EA-092 — VisioneCircolari

- **ID artefatto:** `EA92`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA92.txt` (`sha256: 1df72334bf65...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_092(UC-EA-092<br/>VisioneCircolari)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_092
  UC_EA_092 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il cittadino ha avuto accesso al sistema

## Flusso principale

1. **[ACT-CITTADINO]** Il cittadino accede all'area circolari mediante l'apposito link
2. **[SISTEMA]** Il sistema visualizza l'elenco numerato delle circolari
3. **[ACT-CITTADINO]** Il cittadino sceglie la circolare mediante link
4. **[SISTEMA]** Il sistema visualizza la circolare scelta

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-092.A01` → `UC-EA-139`: nel caso di fallimenti tecnici il sistema richiama il caso d'uso ServizioNonDisponibile

## Postcondizioni

- Il sistema mostra la circolare
- nel caso di fallimenti tecnici il sistema richiama il caso d'uso ServizioNonDisponibile

## Requisiti di qualità

- Non previsti

## Note di normalizzazione

- override manuale: EA92.json
