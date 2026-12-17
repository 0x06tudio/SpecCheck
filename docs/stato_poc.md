# Stato del Proof of Concept (RTB — 18/12/2026)

Confronto tra quanto concordato con il proponente (e-mail successiva alla call
del 13/11), i requisiti del capitolato C9, i casi d'uso dell'Analisi dei
Requisiti (Area 1) e le metriche del Piano di Qualifica.

## 1. Obiettivi concordati per il PoC

| Obiettivo (e-mail al proponente) | Stato | Evidenza |
| --- | --- | --- |
| Architettura *sidecar* testabile e script di installazione unificati per OpenCode | ✅ | `prototype/speccheck/cli.py` (CLI one-shot, codici di uscita stabili, handshake `version`), `plugins/speccheck.ts`, `scripts/install-opencode.{sh,ps1}` con `--venv`, `--init`, `--uninstall` e puntatore `.opencode/speccheck.json` |
| Moduli di ingestion e parsing di diagrammi dei casi d'uso (Mermaid/XMI) e specifiche | ✅ | Mermaid (flowchart e `usecase-beta`), PlantUML, XMI 2.x, schede Markdown IT/EN, requisiti Markdown con tracce dichiarate; IR di progetto validata da JSON Schema |
| Algoritmi deterministici e semantici di confronto UC ↔ requisiti | ✅ | `compare/verify.py`: scoping (BM25 + copertura pesata + embedding opz.), regole su obblighi, attori, negazioni, omissioni, guardie, vincoli di qualità; NLI opzionale ristretto ai requisiti in scope |
| Collaudo su progetto preesistente con report delle discrepanze a terminale | ✅ | eANCI (12 UC dev: accuracy 100% sulla specifica con anomalie, 11/12 su quella pulita) + iTrust (8 UC, inglese, PlantUML: 100% su entrambe); dashboard a terminale e report HTML |

## 2. Requisiti obbligatori del capitolato

| # | Requisito | PoC | Note |
| --- | --- | --- | --- |
| 1 | Lettura dei diagrammi dei casi d'uso | ✅ | Mermaid, PlantUML, XMI; immagini in via sperimentale (skill `speccheck-ingest`, marcatura `extraction=vlm`) |
| 2 | Lettura della documentazione aggiuntiva dei casi d'uso | ✅ | schede Markdown (IT/EN) fuse con i diagrammi per identificativo |
| 3 | Lettura delle specifiche dei requisiti | ✅ | Markdown (heading o liste), file o cartella, tracce `Fonte:`/`Source:` |
| 4 | Confronto UC ↔ specifiche (anche 1 UC → più requisiti) | ✅ | scoping 1-a-molti, collegamenti dichiarati con precedenza su quelli inferiti |
| 5 | Verifica di rispondenza e segnalazione delle non coincidenze | ✅ | esiti `COVERED/PARTIAL/CONTRADICTION/MISSING`, `GOLD_PLATING`, `DANGLING_TRACE`, avvisi `SUSPICIOUS_TRACE` |
| 6–8 | Lettura del codice e confronto con i requisiti | ⏳ MVP | solo baseline di retrieval UC → classi su eANCI (Hit@5 0,8974, MRR 0,7128); studio in `tecnologie_esplorative` |
| 9 | Dashboard dello stato di realizzazione | ✅ (UC → requisiti) | barre di avanzamento, tabella per UC, discrepanze, gold plating, tracce pendenti; la colonna requisiti → codice è dichiarata "non ancora verificata" |
| — | Pacchetto unico con installazione | ✅ | installer Bash/PowerShell equivalenti |
| — | Test automatici | ✅ | 78 test (57 senza corpus eANCI originale), CI su ogni PR con prova del sidecar su entrambi i progetti di collaudo |
| — | Manuale utente e di estensione | ✅ (bozza PoC) | `docs/manuale_utente.md`, `docs/manuale_estensione.md` |

Requisiti opzionali: **dashboard grafica** anticipata come report HTML
autocontenuto (`--html`); lettura PDF e copertura del codice non tracciato
restano per l'MVP.

## 3. Casi d'uso dell'Analisi dei Requisiti (Area 1)

| UC | Titolo | PoC | Comando/modulo |
| --- | --- | --- | --- |
| UC-01 | Caricamento specifica UC in Markdown | ✅ | `ingest`, `parse_uc_markdown` |
| UC-02 | Inizializzazione dell'ambiente | ✅ | `init` (config, `.speccheck/`, blocco AGENTS.md; 2a già inizializzato, 3a permessi) |
| UC-03 | Acquisizione batch di una directory | ✅ | `load_model` ricorsivo; 3a errori parziali registrati, acquisizione prosegue |
| UC-04 | Diagramma Mermaid | ✅ | include, extend, generalizzazione, attori |
| UC-05 | Diagramma PlantUML | ✅ | alias, `<<include>>`/`<<extend>>`, generalizzazione; 2a delimitatori mancanti, 3a alias non dichiarato (avviso) |
| UC-06 | Modello XMI | ✅ | 2a XML malformato/namespace, 3a nessun caso d'uso |
| UC-07 | Diagramma PNG (sperimentale) | 🟡 | trascrizione guidata dalla skill + provenienza `vlm`; nessuna chiamata VLM diretta dal sidecar |
| UC-08 | Conversione nella rappresentazione intermedia | ✅ | `model/ir.py` (attori, UC, relazioni, provenienza, checksum); 2a conflitto di ID segnalato |
| UC-09 | Validazione JSON Schema | ✅ | `uc.schema.json` + `ir.schema.json`; 2a blocca il salvataggio; 3a riferimenti pendenti (`lint`) |
| UC-10 | Completezza e coerenza | ✅ | `lint`: attori, scenari, pre/post, cicli, attori isolati, numerazione |
| UC-11 | Sanitizzazione contro prompt injection | ✅ | `security.py`, avvisi in `ingest`/`lint`/dashboard, regola nelle skill e in AGENTS.md |
| UC-12 | Checksum e aggiornamento incrementale | ✅ | `ingest` confronta SHA-256 e riporta UC aggiunti/modificati/rimossi |
| UC-13 | Risoluzione guidata delle ambiguità | 🟡 | delegata alla skill (domande mirate all'utente, poi nuovo `ingest`) |
| UC-14 | Consultazione delle specifiche acquisite | ✅ | `show`, `show --id` |
| UC-15 | Esportazione dell'IR | ✅ | `export --out` (2a richiede `--force` se non valida) |

## 4. Metriche del Piano di Qualifica (fase PoC)

| Codice | Metrica | Soglia | Misurato |
| --- | --- | --- | --- |
| MPD-01 | Validità IR (`uc.schema.json`) | 100% | 100% (139/139 eANCI, 8/8 iTrust) |
| MPD-02 | Retrieval UC → codice, Hit@5 | ≥ 85% | 89,74% (BM25, eANCI) |
| MPD-03 | MRR retrieval | ≥ 0,65 | 0,7128 |
| MPD-04 | Precision anomalie UC ↔ requisiti | ≥ 80% | 91,7% (11 UC anomali individuati su 12 segnalati; unico falso positivo `UC-EA-019`, specifica pulita eANCI) |
| MPD-05 | Recall anomalie UC ↔ requisiti | ≥ 80% | 100% (11/11 UC anomali di eANCI e iTrust) |
| MPD-06 | Ripetibilità test automatici | 100% | 100% (dataset rigenerato byte per byte identico) |

Precision e recall sono calcolate considerando "anomalo" ogni esito diverso da
`COVERED`, sulle specifiche pulite e con anomalie dei due progetti.
I benchmark sono di sviluppo (le regole sono state messe a punto su di essi):
dimostrano la fattibilità e la portabilità, non una stima di generalizzazione.

## 5. Cosa è cambiato rispetto alla versione precedente del PoC

- **Motore indipendente dal progetto**: rimossi dal motore di verifica i
  termini cablati di eANCI (ruoli degli attori, gestori di errore, "sportello",
  "inizializzazione"…) sostituiti da regole generiche guidate dal lessico della
  lingua e dal modello acquisito; aggiunto il profilo inglese.
- **Tracciamento dichiarato** (`Fonte:`/`Source:`) con rilevazione di tracce
  pendenti e collegamenti sospetti; identificativi configurabili.
- **Nuovi ingressi**: PlantUML, schede Markdown in inglese, cartelle miste e
  ricorsive con fusione diagramma + scheda, provenienza delle informazioni.
- **CLI di prodotto** (`init`, `ingest`, `lint`, `show`, `export`, `version`)
  separata dalla pipeline di preparazione di eANCI
  (`python -m speccheck.datasets.eanci`).
- **Integrazione OpenCode**: cinque tool nel plugin, percorsi risolti nel
  progetto analizzato (prima erano risolti nella cartella di SpecCheck),
  handshake di protocollo, nuove skill e comandi, installer completi.
- **Secondo progetto di collaudo** (iTrust) e test di portabilità.

## 6. Rischi e lavoro per l'MVP

1. Verifica requisiti → codice (requisiti 6–8) con analisi statica + LLM.
2. Valutazione su un set *held-out* (split `test` di eANCI con specifica
   indipendente) per stimare la generalizzazione delle regole.
3. Prove sistematiche con modelli locali (Gemma 4 26B, Qwen 3.8 27B).
4. Lettura PDF e copertura del codice non tracciato (opzionali).
5. Pacchettizzazione del sidecar come binario autonomo per piattaforma.
