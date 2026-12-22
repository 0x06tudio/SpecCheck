# UC-EA-085 — RicercaFascicoloEdilizio

- **ID artefatto:** `EA85`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA85.txt` (`sha256: edec30f732a4...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_085(UC-EA-085<br/>RicercaFascicoloEdilizio)
    UC_EA_138(UC-EA-138)
    UC_EA_139(UC-EA-139)
    UC_EA_087(UC-EA-087)
  end
  ACT_CITTADINO --> UC_EA_085
  UC_EA_085 -.->|include| UC_EA_138
  UC_EA_085 -.->|include| UC_EA_139
  UC_EA_085 -.->|include| UC_EA_087
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il cittadino si è autenticato nel sistema

## Flusso principale

1. **[ACT-CITTADINO]** Il cittadino accede all'area di ricerca
2. **[SISTEMA]** Il sistema visualizza la form per l'inserimento della chiave di ricerca
3. **[ACT-CITTADINO]** Il cittadino inserisce la chiave di ricerca
4. **[SISTEMA]** Il sistema mostra i risultati della ricerca
5. **[ACT-CITTADINO]** Il cittadino seleziona il fascicolo
6. **[SISTEMA]** Il sistema visualizza il fascicolo

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-138`, `UC-EA-139`, `UC-EA-087`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-085.A01` → `UC-EA-138`: Nel caso in cui il cittadino non è trovato il sistema richiama il caso d'uso DatiErrati
  - `UC-EA-085.A02` → `UC-EA-139`: Nel caso di fallimenti tecnici il sistema richiama il caso d'uso ServizioNonDisponibile
  - `UC-EA-085.A03` → `UC-EA-087`: Se il cittadino vuole una copia del fascicolo trovato, chiama il caso d'uso RichiestaCopiaFascicoloEdilizio

## Postcondizioni

- Il sistema visualizza il fascicolo
- Nel caso in cui il cittadino non è trovato il sistema richiama il caso d'uso DatiErrati
- Nel caso di fallimenti tecnici il sistema richiama il caso d'uso ServizioNonDisponibile
- Se il cittadino vuole una copia del fascicolo trovato, chiama il caso d'uso RichiestaCopiaFascicoloEdilizio

## Requisiti di qualità

- Non previsti

## Note di normalizzazione

- override manuale: EA85.json
