# UC-EA-087 — RichiestaCopiaFascicoloEdilizio

- **ID artefatto:** `EA87`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA87.txt` (`sha256: 492ce62746dd...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  ACT_IMPIEGATO([ACT-IMPIEGATO])
  subgraph SYS["eANCI"]
    UC_EA_087(UC-EA-087<br/>RichiestaCopiaFascicoloEdilizio)
    UC_EA_085(UC-EA-085)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_087
  ACT_IMPIEGATO --> UC_EA_087
  UC_EA_087 -.->|include| UC_EA_085
  UC_EA_087 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** `ACT-IMPIEGATO`
- **Sistema:** `eANCI`

## Precondizioni

- Include RicercaFascicoloEdilizio

## Flusso principale

1. **[ACT-CITTADINO]** Il cittadino richiede la copia del fascicolo mediante apposito pulsante
2. **[SISTEMA]** Ilsistemainvialarichiestaall'impiegato
3. **[SISTEMA]** Il sistema notifica al cittadino che la richiesta è stata inoltrata e la copia gli sarà a breve inviata

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-085`, `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-087.A01` → `UC-EA-139`: nel caso di fallimenti tecnici il sistema richiama il caso d'uso ServizioNonDisponibile

## Postcondizioni

- Il sistema provvede ad inviare la richiesta all'impiegato Il sistema notifica al cittadino che la richiesta è stata inoltrata e la copia gli sarà a breve inviata
- nel caso di fallimenti tecnici il sistema richiama il caso d'uso ServizioNonDisponibile

## Requisiti di qualità

- Non previsti
