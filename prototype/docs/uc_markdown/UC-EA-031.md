# UC-EA-031 — RichiestaCartaDiIdentitàAccettata

- **ID artefatto:** `EA31`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA31.txt` (`sha256: bf2fa4d371e7...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_IMPIEGATO([ACT-IMPIEGATO])
  ACT_CITTADINO([ACT-CITTADINO])
  subgraph SYS["eANCI"]
    UC_EA_031(UC-EA-031<br/>RichiestaCartaDiIdentitàAccettata)
    UC_EA_030(UC-EA-030)
  end
  ACT_IMPIEGATO --> UC_EA_031
  ACT_CITTADINO --> UC_EA_031
  UC_EA_031 -.->|extend| UC_EA_030
```

## Attori

- **Principali:** `ACT-IMPIEGATO`
- **Secondari:** `ACT-CITTADINO`
- **Sistema:** `eANCI`

## Precondizioni

- L'impiegato si è autenticato nel sistema.
- Questo caso d'uso estende RichiestaCartaDiIdentità e si verifica quando l'impiegato conferma la richiesta del cittadino.

## Flusso principale

1. **[ACT-IMPIEGATO]** L'impiegato visualizza la notifica ricevuta.
2. **[SISTEMA]** Il sistema mostra all'impiegato la richiesta di creazione della carta d'identità da parte del cittadino.
3. **[ACT-IMPIEGATO]** L'impiegato certifica la validità della richiesta controllando l'esattezza dei dati e abilita la procedura per la creazione della carta d'identità.
4. **[SISTEMA]** Il sistema invia una e-mail di conferma al cittadino che ha richiesto la creazione della carta d'identità.
5. **[ACT-CITTADINO]** Il cittadino si reca allo sportello.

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
- override manuale: EA31.json
