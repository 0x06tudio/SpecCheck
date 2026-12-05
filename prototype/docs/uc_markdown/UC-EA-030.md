# UC-EA-030 — RichiestaCartaDiIdentita

- **ID artefatto:** `EA30`
- **Livello formalismo:** `L2`
- **Sorgente:** `uc/EA30.txt` (`sha256: 39d93d9f39cc...`)

## Diagramma dei Casi d'Uso

```mermaid
flowchart LR
  ACT_CITTADINO([ACT-CITTADINO])
  ACT_IMPIEGATO([ACT-IMPIEGATO])
  subgraph SYS["eANCI"]
    UC_EA_030(UC-EA-030<br/>RichiestaCartaDiIdentita)
    UC_EA_032(UC-EA-032)
    UC_EA_031(UC-EA-031)
    UC_EA_139(UC-EA-139)
  end
  ACT_CITTADINO --> UC_EA_030
  ACT_IMPIEGATO --> UC_EA_030
  UC_EA_030 -.->|include| UC_EA_032
  UC_EA_030 -.->|include| UC_EA_031
  UC_EA_030 -.->|include| UC_EA_139
```

## Attori

- **Principali:** `ACT-CITTADINO`
- **Secondari:** `ACT-IMPIEGATO`
- **Sistema:** `eANCI`

## Precondizioni

- Il Cittadino si è autenticato nel sistema. Il cittadino esercita la patria potestà sull'interessato.

## Flusso principale

1. **[ACT-CITTADINO]** Il Cittadino visualizza lo stato di famiglia e seleziona un componente della famiglia.
2. **[SISTEMA]** Il sistema mostra un form per inserimento dei dati personali(Altezza, segni particolari ecc.
3. **[ACT-CITTADINO]** Il cittadino inserisce i dati, seleziona la modalità di pagamento e preme il tasto conferma.
4. **[SISTEMA]** Il sistema mostra la schermata con la documentazione da esibire allo sportello nei giorni e orari di apertura dell'ufficio.
5. **[ACT-CITTADINO]** Il cittadino conferma l'operazione.
6. **[SISTEMA]** Il sistema notifica all'impiegato la richiesta.

## Relazioni e Flussi alternativi

- **Include:** `UC-EA-032`, `UC-EA-031`, `UC-EA-139`
- **Estende:** nessuna
- **Alternative:**
  - `UC-EA-030.A01` → `UC-EA-032`: L'impiegato riceve la pratica e sceglie se accettarla o meno, richiamando rispettivamente il caso d'uso RichiestaCartaDiIdentitàRifiutata o RichiestaCartaDiIdentitàAccettata
  - `UC-EA-030.A02` → `UC-EA-031`: L'impiegato riceve la pratica e sceglie se accettarla o meno, richiamando rispettivamente il caso d'uso RichiestaCartaDiIdentitàRifiutata o RichiestaCartaDiIdentitàAccettata
  - `UC-EA-030.A03` → `UC-EA-139`: Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Postcondizioni

- L'impiegato riceve la pratica e sceglie se accettarla o meno, richiamando rispettivamente il caso d'uso RichiestaCartaDiIdentitàRifiutata o RichiestaCartaDiIdentitàAccettata
- Nel caso in cui il servizio non è disponibile viene richiamato il caso d'uso ServizioNonDisponibile.

## Requisiti di qualità

- Non previsti
