# UC-EA-034 — RichiestaCertificatiTerzi

- **ID artefatto:** `EA34`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA34.txt` (`sha256: 297d58b25ae0...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_034(UC-EA-034<br/>RichiestaCertificatiTerzi)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_034
  UC_EA_034 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** nessuno
- **Sistema:** `eANCI`

## Precondizioni

- Il cittadino si è autenticato nel sistema.

## Flusso principale

1. **[ACT-CITTADINO]** Il cittadino seleziona uno specifico certificato(certificati anagrafici, certificati di stato civile).
2. **[SISTEMA]** Il sistema visualizza il form per l'inserimento dei dati della persona interessata.
3. **[ACT-CITTADINO]** Il cittadino inserisce i dati della persona interessata (vedi nota).
4. **[SISTEMA]** Il sistema memorizza in un apposito modulo i dati del cittadino e dell'interessato
5. **[SISTEMA]** Il sistema mostra una schermata con il certificato richiesto.
6. **[ACT-CITTADINO]** Il cittadino seleziona la modalità di pagamento e di spedizione.
7. **[SISTEMA]** Il sistema invia il certificato.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-034.A01` → `UC-EA-139`: Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- Il sistema invia il certificato
- Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- `QR-01` `[manual]`: Nota: Nel caso in cui il cittadino non è un parente stretto dell'interessato nei dati da inserire, deve specificare una motivazione valida di richiesta del certificato.
