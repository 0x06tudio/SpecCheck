# Prototipo SpecCheck (sidecar Python)

Proof of Concept del sidecar deterministico di SpecCheck: acquisizione dei casi
d'uso (Mermaid, PlantUML, XMI, schede Markdown), rappresentazione intermedia
validata, controlli sul modello, confronto casi d'uso → requisiti e dashboard
delle discrepanze (terminale, JSON, HTML). Il prodotto è indipendente dal
progetto analizzato; eANCI e iTrust sono i due progetti di collaudo.

Il confronto requisiti → codice resta fuori dal perimetro del PoC (MVP).

## Requisiti e avvio rapido

Serve Python 3.10+ (CI su 3.12). Dalla cartella `prototype/`:

```bash
python -m pip install -r requirements.txt
python scripts/check.py        # coerenza del dataset eANCI versionato
python -m pytest -q            # 57 test superati, 21 saltati senza EANCI_PATH
```

I 21 test saltati leggono il corpus eANCI originale; per abilitarli impostare
`EANCI_PATH` alla cartella esterna con `uc/`, `cc/`, `answer_req_code.xml` e
`AnswerSet.csv` (con il corpus: 78 test superati).

```powershell
$env:EANCI_PATH = "C:\percorso\a\eANCI"; python -m pytest -q
```

## Organizzazione del codice

| Area | Moduli | Note |
| --- | --- | --- |
| Prodotto (sidecar) | `cli.py`, `config.py`, `ingest/`, `model/`, `lang/`, `compare/verify.py`, `report/`, `security.py`, `schema/` | indipendente dal progetto analizzato |
| Esperimenti | `experiments.py` (`compare-uc-req`, `diagnose-uc-req`), `compare/trace.py`, `compare/entailment.py`, `retrieve/hybrid.py` | retrieval ibrido e NLI opzionali |
| Dataset di collaudo | `datasets/eanci/` + `normalize/`, `ingest/rtf.py`, `dataset/links.py` | preparazione del toy project eANCI, non usata dal prodotto |
| Progetti di collaudo | `examples/eanci/`, `examples/itrust/` | stessa struttura da "progetto esterno" |

## Comandi di prodotto

Tutti i comandi si eseguono dalla cartella del progetto analizzato (dove vive
`.speccheck/config.json`); fuori dal repository usare
`scripts/speccheck-sidecar.sh` / `.ps1`, che impostano `PYTHONPATH`.

| Comando | Scopo |
| --- | --- |
| `init [--use-cases P] [--requirements P] [--docs P] [--language auto\|it\|en] [--force]` | crea `.speccheck/config.json` e il blocco SpecCheck in `AGENTS.md` |
| `ingest [--input P] [--docs P] [--format json]` | acquisisce i casi d'uso, valida lo schema, salva `.speccheck/ir.json`, riporta le differenze rispetto all'acquisizione precedente |
| `lint [--input P]` | completezza e coerenza del modello (cicli, attori, scenari, riferimenti pendenti) e prompt injection |
| `show [--id UC]` | consultazione del modello acquisito |
| `export --out P [--force]` | esporta l'IR validata |
| `verify-uc-req [--input P] [--requirements P] [--docs P] [--out R.json] [--html R.html]` | confronto UC → requisiti e dashboard |
| `dashboard --report R.json [--html R.html]` | riapre un report salvato |
| `version` | versione del sidecar e del protocollo (handshake del plugin) |

Codici di uscita: `0` ok, `1` errore di input, `2` validazione non superata,
`3` discrepanze con `--fail-on-discrepancies`.

## Collaudo su due progetti

I due progetti hanno la stessa struttura in `examples/` (vedi
[`examples/README.md`](examples/README.md)) e si provano con gli stessi comandi.

### eANCI (italiano, XMI + schede Markdown) — `examples/eanci/`

```bash
cd examples/eanci && export PYTHONPATH=../..
python -m speccheck.cli ingest && python -m speccheck.cli lint
python -m speccheck.cli verify-uc-req --requirements benchmark/requirements_anomalies.md \
  --truth benchmark/truth.json --truth-field matched_reqs_anomalous --html .speccheck/reports/eanci.html
```

L'esempio è una copia (verificata da un test) degli artefatti generati dalla
pipeline del dataset in `dataset/eanci/` e `docs/`, che restano la fonte.

| Specifica | Esito | Accuracy |
| --- | --- | --- |
| `dev_requirements_clean.md` | 11 `COVERED`, 1 `PARTIAL` (`UC-EA-019.PRE01`: la precondizione "cittadino autenticato" non compare nella specifica, la ground truth la considera coperta), nessun gold plating | 91,7% |
| `dev_requirements_anomalies.md` | `COVERED=6`, `PARTIAL=3`, `CONTRADICTION=2`, `MISSING=1`, 2 `GOLD_PLATING` | 100% |

Con `--truth` il report include anche la precisione dei collegamenti UC →
requisiti (`link_metrics`): 88,9% sulla specifica pulita e 92,3% su quella con
anomalie (recall 100%); i collegamenti in eccesso riguardano `UC-EA-003`.

### iTrust (inglese, PlantUML + schede Markdown, tracce dichiarate) — `examples/itrust/`

```bash
cd examples/itrust && export PYTHONPATH=../..
python -m speccheck.cli ingest && python -m speccheck.cli lint
python -m speccheck.cli verify-uc-req --requirements benchmark/requirements_anomalies.md \
  --truth benchmark/truth.json --truth-field matched_reqs_anomalous
```

| Specifica | Esito | Accuracy |
| --- | --- | --- |
| `docs/requirements/requirements.md` | 8 `COVERED` | 100% |
| `benchmark/requirements_anomalies.md` | `COVERED=3`, `PARTIAL=2`, `CONTRADICTION=2`, `MISSING=1`, 1 `GOLD_PLATING`, 1 `DANGLING_TRACE` | 100% |

Gli stessi esiti si ottengono con `--no-declared-traces` (solo tracciamento
inferito). Il motore non contiene vocabolario di eANCI o iTrust: lingua,
ruoli degli attori, nomi dei casi d'uso e gestori richiamati vengono ricavati
dai documenti; il test `test_engine_has_no_project_specific_vocabulary` lo
impedisce in futuro. Entrambi sono benchmark di sviluppo, non stime di
generalizzazione: lo split `test` di eANCI (27 UC) non ha ancora una
specifica indipendente.

## Come funziona la verifica UC → requisiti

1. **Scoping**: per ogni caso d'uso si selezionano i requisiti pertinenti
   (1-a-molti). Se la specifica dichiara le fonti (`- **Fonte:** UC-01`), i
   collegamenti dichiarati hanno la precedenza; altrimenti si combinano
   copertura pesata (IDF) del nome del caso d'uso, BM25 su stem, sovrapposizione
   dei vincoli di qualità, menzione dell'attore ed eventuali embedding.
2. **Obblighi**: passi, precondizioni, alternative, postcondizioni e requisiti
   di qualità del caso d'uso diventano obblighi verificabili.
3. **Regole** (guidate dal lessico della lingua): esclusione/inversione degli
   attori, obblighi negati ("senza inviare", "never"), omissioni dichiarate
   ("senza richiedere conferme"), guardie di stato, conferme dell'utente,
   controlli di unicità, gestori richiamati per nome (es. `DatiErrati`),
   riferimenti puntuali (es. "data format 6.4"), soglie numeriche e formati
   dei vincoli di qualità, copertura lessicale minima.
4. **NLI opzionale** (`--nli-model`) limitato ai requisiti in scope: può solo
   confermare una copertura, non dichiarare contraddizioni da sola.
5. **Esiti**: per UC `COVERED`/`PARTIAL`/`CONTRADICTION`/`MISSING`; per
   requisito `GOLD_PLATING`/`DANGLING_TRACE`; avvisi `SUSPICIOUS_TRACE` e
   `UNDECLARED_TRACE` sui collegamenti dichiarati.

## Integrazione OpenCode

Skill, comandi e plugin sono nella radice del repository; l'installazione è
descritta in [`../docs/manuale_utente.md`](../docs/manuale_utente.md). Il
plugin registra `speccheck_init`, `speccheck_parse_artifacts`,
`speccheck_lint`, `speccheck_show` e `speccheck_uc_req`, esegue il sidecar
nella cartella del progetto analizzato e verifica la versione del protocollo.
La versione precedente del collegamento è stata provata con OpenCode 2.3.0 e
un modello locale Ollama (`qwen3-coder:30b`); il plugin attuale è verificato
con il type-check su `@opencode/plugin` 2.6.1 e con una prova di esecuzione dei
tool su iTrust.

## Rigenerazione del dataset eANCI

```bash
python -m speccheck.datasets.eanci all --eanci "$EANCI_PATH"
python scripts/check.py
```

Con il corpus originale, la rigenerazione produce artefatti identici a quelli
versionati (`dataset/eanci/`, `docs/diagrammi/`, `docs/uc_markdown/`,
`bench/baseline.json`). Per compatibilità `python -m speccheck.cli all --eanci`
resta disponibile. Il dataset completo non è incluso nel repository.

## Esperimenti: confronto semantico e diagnosi NLI

Il comando `compare-uc-req` legge i requisiti indipendenti da heading Markdown
`### RF-... — Titolo` / `### RNF-... — Titolo`, propone i requisiti più
pertinenti per ogni caso d'uso e salva punteggi e testi sorgente come evidenze:

```powershell
python -m speccheck.cli compare-uc-req `
  --requirements dataset/eanci/benchmark/dev_requirements_clean.md `
  --truth dataset/eanci/benchmark/dev_anomalies_truth.json `
  --truth-field matched_reqs_clean `
  --out bench/uc_req_clean.json
```

Senza `--semantic-model` il retrieval usa BM25. Per abilitare anche gli
embedding locali, installare `sentence-transformers` nell'ambiente Python e
specificare un modello multilingue disponibile localmente o scaricabile:

```powershell
python -m pip install sentence-transformers
python -m speccheck.cli compare-uc-req `
  --semantic-model sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 `
  --requirements dataset/eanci/benchmark/dev_requirements_clean.md `
  --truth dataset/eanci/benchmark/dev_anomalies_truth.json `
  --out bench/uc_req_hybrid.json
```

Il report include metriche di retrieval (Precision@k, Recall@k, MRR e Hit@k)
solo quando è fornita la ground truth. Non classifica automaticamente le
anomalie: similarità e candidati sono supporto alla revisione, non prova di
copertura o correttezza.

### Diagnosi di copertura e contraddizioni

Il comando `diagnose-uc-req` confronta separatamente i passi, le alternative,
le pre/postcondizioni e i requisiti di qualità con i requisiti candidati. Un
modello NLI valuta ogni coppia requisito-obbligo come entailment, neutralità o
contraddizione; il report aggrega gli esiti in `COVERED`, `PARTIAL`, `MISSING`
o `NEEDS_REVIEW` e salva le evidenze. Una predizione NLI di contraddizione è
confermata solo se resta alta anche invertendo premessa e ipotesi; i segnali
discordanti sono candidati da verificare e non bastano da soli a dichiarare il
caso d'uso contraddittorio. Un entailment forte nel verso requisito-obbligo
prevale su una contraddizione predetta solo invertendo la coppia; una
contraddizione resta confermata solo se è alta in entrambi i versi.
`NEEDS_REVIEW` viene trattato come astensione nelle metriche;
`MISSING` significa che non è stata trovata evidenza tra i candidati, non che
l'assenza sia dimostrata.

NLI ed embedding sono opzionali e non fanno parte delle dipendenze minime.
Installare PyTorch e i pacchetti dei modelli nello stesso ambiente Python usato
dalla CLI:

```powershell
python -m pip install torch transformers sentence-transformers
```

Per usare una GPU, installare la build PyTorch compatibile con il sistema,
la GPU e i driver seguendo il [selettore ufficiale PyTorch](https://pytorch.org/get-started/locally/).
La pipeline usa `--device auto` per selezionare CUDA quando disponibile e
altrimenti CPU; `--device cuda` forza CUDA e fallisce se non è utilizzabile.

Esempio con un checkpoint NLI multilingue (il primo avvio scarica il modello se
non è già disponibile nella cache):

```powershell
$nli = "MoritzLaurer/mDeBERTa-v3-base-mnli-xnli"
python -m speccheck.cli diagnose-uc-req `
  --nli-model $nli `
  --device auto `
  --batch-size 4 `
  --requirements dataset/eanci/benchmark/dev_requirements_clean.md `
  --truth dataset/eanci/benchmark/dev_anomalies_truth.json `
  --truth-field matched_reqs_clean `
  --out bench/uc_req_diagnosis_clean.json

python -m speccheck.cli diagnose-uc-req `
  --nli-model $nli `
  --device auto `
  --requirements dataset/eanci/benchmark/dev_requirements_anomalies.md `
  --truth dataset/eanci/benchmark/dev_anomalies_truth.json `
  --truth-field matched_reqs_anomalous `
  --out bench/uc_req_diagnosis_anomalies.json
```

`--threshold` (default `0.7`) regola la confidenza minima NLI;
`--candidate-k` (default `5`) limita quanti requisiti vengono verificati per
obbligo. Con `--semantic-model` si può usare il retrieval ibrido prima dell'NLI.
`--device auto` è il default e usa CUDA se PyTorch e i driver la rendono
disponibile, altrimenti CPU.
Durante l'analisi il comando stampa su stderr l'avanzamento per caso d'uso;
con un modello su CPU l'elaborazione può richiedere tempo dopo il caricamento
dei pesi. Ridurre `--candidate-k` accelera una prova esplorativa, ma cambia le
condizioni e le metriche del confronto.
Per valutare senza accesso alla rete, usare un percorso di modello già scaricato
e aggiungere `--local-files-only`. Le metriche includono accuracy, macro-F1, precision/recall/F1 per classe,
matrice di confusione, copertura delle predizioni e accuracy sulle sole
predizioni non astenute; tarare soglie sul set `dev` e riservare un set distinto
alla valutazione finale.

Questo è un baseline sperimentale: l'NLI non è una verifica formale, la
segmentazione non garantisce di isolare ogni singola condizione dentro un
requisito lungo e la qualità dipende dal checkpoint scelto. Prima di
interpretare le metriche, revisionare report ed errori sul benchmark.

### Risultati sperimentali con modelli NLI reali

> Misure raccolte prima della generalizzazione del motore (versione 0.1);
> vanno ripetute con la versione corrente prima di essere citate.

Per ripetere la verifica combinata sullo split `dev` pulito:

```powershell
python -m speccheck.cli verify-uc-req `
  --input docs/diagrammi/xmi/eanci_dev.xmi `
  --docs docs/uc_markdown `
  --requirements dataset/eanci/benchmark/dev_requirements_clean.md `
  --semantic-model sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 `
  --nli-model MoritzLaurer/mDeBERTa-v3-base-mnli-xnli `
  --device auto `
  --out bench/uc_req_verify_semantic_clean.json
```

`--device auto` usa CUDA quando PyTorch la rileva e altrimenti usa CPU; si può
impostare `cuda` esplicitamente solo se è disponibile una build CUDA di PyTorch.
La prova con i checkpoint reali ha eseguito NLI e retrieval ibrido, ma non ha
superato il controllo sul corpus pulito: NLI da solo ha classificato
`UC-EA-018` come `CONTRADICTION`; con retrieval ibrido sono risultati
`CONTRADICTION` sia `UC-EA-018` sia `UC-EA-032` (accuracy `0.8333` su 12 UC
attesi `COVERED`). Inoltre `UC-EA-019.PRE01` risulta `COVERED` con copertura
lessicale del 33% su `RF-DEV-04`. Sono falsi positivi da revisionare, non prove
che il modello sia pronto all'uso. Non tarare le soglie su questi soli esempi:
serve una ground truth indipendente per la valutazione finale.

Sul `dev` anomalo, retrieval ibrido + NLI ha ottenuto accuracy `0.9167` e
macro-F1 `0.90` su 12 UC; un UC atteso `PARTIAL` è stato classificato
`CONTRADICTION`. Sono risultati esplorativi sul benchmark di sviluppo, non una
stima di generalizzazione.

## Copia pulita e flusso Git

Se si trasferisce il prototipo in un altro clone, copiare il contenuto senza
portare cache, dati originali o metadati Git del clone sorgente. Da PowerShell:

```powershell
$src = "C:\percorso\SpecCheck\prototype"
$dst = "C:\percorso\repo\prototype"
robocopy $src $dst /E /XD .git .venv .pytest_cache __pycache__ raw /XF *.pyc
if ($LASTEXITCODE -ge 8) { throw "robocopy fallito: $LASTEXITCODE" }
```

Il `.gitignore` del repository esclude già cache Python e `raw/`. Nel manifest,
`source` deve rimanere `eANCI (dataset esterno)`, mai un percorso locale; la CLI
lo scrive già in forma portabile. Per correggere un manifest importato da una
copia precedente:

```powershell
$manifestPath = "C:\percorso\repo\prototype\dataset\eanci\manifest.json"
$manifest = Get-Content $manifestPath -Raw | ConvertFrom-Json
$manifest.source = "eANCI (dataset esterno)"
$manifest | ConvertTo-Json -Depth 10 | Set-Content $manifestPath -Encoding utf8
```

Ogni modifica va su un branch dedicato e arriva su `main` esclusivamente tramite
pull request. Prima del merge, una persona diversa dall'autore effettua la
revisione (verificatore) e una seconda persona distinta approva (responsabile); la CI deve essere verde. Dopo
il merge la PR si chiude e il branch dedicato viene eliminato. La CI viene
eseguita sui push a `main` e su ogni PR diretta a `main`.

Esempio per una modifica chiamata `readme-ci`, dal clone aggiornato:

```powershell
git switch main
git pull --ff-only origin main
git switch -c feat/readme-ci
git status
git add .gitignore .github\workflows\ci.yml prototype
git commit -m "docs: aggiorna README e CI del prototipo"
git push -u origin feat/readme-ci
gh pr create --base main --head feat/readme-ci --title "Aggiorna README e CI del prototipo"
```

## Limiti attuali

- Il confronto requisiti ↔ codice non è ancora implementato (MVP); è
  disponibile solo la baseline di retrieval BM25 UC → classi su eANCI.
- Lingue supportate dal lessico: italiano e inglese.
- L'acquisizione da immagini è guidata dalla skill (trascrizione del modello)
  e va sempre verificata; la lettura di PDF non è implementata.
- Le regole sono state messe a punto sui benchmark di sviluppo: serve una
  valutazione held-out prima di trarre conclusioni sull'accuratezza.

Per provenienza e struttura del corpus eANCI vedere
[`dataset/eanci/README.md`](dataset/eanci/README.md); per baseline e diagrammi
i README nelle rispettive cartelle.
