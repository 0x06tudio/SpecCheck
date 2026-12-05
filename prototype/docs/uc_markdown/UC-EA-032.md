# UC-EA-032 — RichiestaCartaDiIdentitàRifiutata

- **ID artefatto:** `EA32`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA32.txt` (`sha256: c683b207e3bf...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_IMPIEGATO([ACT-IMPIEGATO])
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_032(UC-EA-032<br/>RichiestaCartaDiIdentitàRifiutata)
    UC_EA_030(UC-EA-030)
  end
  ACT_IMPIEGATO --> UC_EA_032
  ACT_CITTADINO --> UC_EA_032
  UC_EA_032 -.->|extend| UC_EA_030
```

## Attori

- **Principali:** `ACT-IMPIEGATO`
- **Secondari:** `ACT-CITTADINO`
- **Sistema:** `eANCI`

## Precondizioni

- L'impiegato si è autenticato nel sistema. Questo caso d'uso estende RichiestaCartaDiIdentità e si verifica quando l'impiegato non conferma la richiesta del cittadino.

## Flusso principale

1. **[ACT-IMPIEGATO]** L'impiegato visualizza la notifica ricevuta.
2. **[SISTEMA]** Il sistema mostra all'impiegato la richiesta di creazione della carta d'identità da parte del cittadino.
3. **[ACT-IMPIEGATO]** L'impiegato rileva un errore nei dati e rifiuta la procedura di creazione della carta d'identità.
4. **[SISTEMA]** Il sistema invia una notifica via e-mail al cittadino che ha richiesto la creazione della carta d'identità.

## Relazioni e Flussi alternativi

- **Include:** nessuna
- **Estende:** `UC-EA-030`
- **Alternative:** nessuna

## Postcondizioni

- Il sistema avvisa il cittadino.

## Requisiti di qualità

- Non previsti

## Note di normalizzazione

- relazione risolta normalizzando accenti: RichiestaCartaDiIdentità -> RichiestaCartaDiIdentita
- override manuale: EA32.json
