# Prototipo SpecCheck

Proof of Concept per l'ingestione e la normalizzazione dei casi d'uso eANCI,
la generazione di diagrammi Mermaid, il retrieval BM25 UC → classi di codice e
il flusso verticale UC → requisiti con dashboard deterministica. Sono
disponibili anche embedding e classificazione NLI opzionali. Il confronto
semantico completo requisiti → codice resta fuori dal perimetro implementato.

## Stato dei dati

Gli artefatti versionati contengono:

- 139 casi d'uso normalizzati e 876 requisiti derivati;
- 567 link gold, con 39 casi d'uso sorgente e 55 classi target;
- 139 diagrammi Mermaid generati;
- Nessun warning di numerazione con buchi e 2 relazioni non risolte. Gli output
  conservano anche altri warning del parser, senza trasformarli in errori
  bloccanti.

La baseline BM25 è valutata sui 39 casi d'uso coperti dai link: P@5 0.5641,
R@5 0.2204, MRR 0.7128, Hit@1 0.5897 e Hit@5 0.8974. È un riferimento
lessicale inferiore, non un requisito del capitolato né una misura di
rilevamento delle anomalie.

## Requisiti e avvio rapido

Serve Python 3.12. I comandi seguenti partono dalla cartella `prototype/`:

```powershell
python -m pip install -r requirements.txt
python scripts/check.py
python -m pytest -q
```

In alternativa, dalla radice del repository:

```powershell
python -m pip install -r prototype/requirements.txt
python prototype/scripts/check.py
python -m pytest -q
```

`scripts/check.py` verifica consistenza, conteggi e baseline del dataset
versionato; `pytest` esegue test unitari e di regressione. Nel checkout
verificato la suite ha riportato 28 test superati e 21 test d'integrazione
saltati.

I controlli sugli artefatti versionati non richiedono i file eANCI originali.
I test d'integrazione in `tests/test_pipeline.py` vengono saltati se i sorgenti
non sono disponibili. Per abilitarli, impostare `EANCI_PATH` alla cartella
esterna contenente `uc/`, `cc/`, `answer_req_code.xml` e `AnswerSet.csv`:

```powershell
$env:EANCI_PATH = "C:\percorso\a\eANCI"
python -m pytest -q
```

In Bash:

```bash
export EANCI_PATH="/percorso/autorizzato/eANCI"
python3 -m pytest -q
```

Per rigenerare l'intera pipeline, sempre da `prototype/`:

```powershell
python -m speccheck.cli all --eanci "$env:EANCI_PATH"
python scripts/check.py
```

`all` aggiorna gli artefatti in `dataset/eanci/`, `docs/diagrammi/generated/`
e `bench/baseline.json`. Il dataset eANCI completo non è incluso nel repository:
una rigenerazione da zero richiede quindi l'accesso autorizzato ai file originali.

## Comandi per verificare il flusso UC → requisiti

Dalla cartella `prototype/`, eseguire la verifica deterministica sul benchmark
pulito e su quello con anomalie. La dashboard viene stampata nel terminale; la
ground truth seleziona i casi annotati e permette di confrontare gli esiti
attesi:

```powershell
python -m speccheck.cli verify-uc-req `
  --input docs/diagrammi/xmi/eanci_dev.xmi `
  --docs docs/uc_markdown `
  --requirements dataset/eanci/benchmark/dev_requirements_clean.md `
  --truth dataset/eanci/benchmark/dev_anomalies_truth.json `
  --truth-field matched_reqs_clean `
  --format terminal

python -m speccheck.cli verify-uc-req `
  --input docs/diagrammi/xmi/eanci_dev.xmi `
  --docs docs/uc_markdown `
  --requirements dataset/eanci/benchmark/dev_requirements_anomalies.md `
  --truth dataset/eanci/benchmark/dev_anomalies_truth.json `
  --truth-field matched_reqs_anomalous `
  --format terminal
```

Per salvare un report aggiungere, per esempio, `--out
bench/uc_req_verify_clean.json`; i report `bench/uc_req_*.json` sono generati
localmente e ignorati da Git. Questa verifica senza modelli è la prova più
rapida del flusso verticale. Il test `dev` è un benchmark di sviluppo, non una
stima di generalizzazione.

Con gli artefatti attuali, il run pulito restituisce 11 `COVERED` e un
`PARTIAL` (`UC-EA-019.PRE01`), senza contraddizioni né requisiti non tracciati.
Il run anomalo restituisce `COVERED=6`, `PARTIAL=3`, `CONTRADICTION=2` e
`MISSING=1`, oltre a due requisiti `GOLD_PLATING`; la sua accuracy rispetto
alla ground truth versionata è 100%. Questi risultati controllano che il flusso
produca gli esiti attesi su questo benchmark, non la generalizzazione su dati
nuovi.

## Confronto semantico UC → requisiti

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

## Flusso verticale UC → Requisiti → Dashboard e Sidecar OpenCode

Oltre alla pipeline sperimentale di benchmark (`compare-uc-req` e `diagnose-uc-req`),
SpecCheck espone un flusso verticale completo che importa diagrammi Mermaid (`.mmd`),
modelli UML/XMI (`.xmi`) o schede Markdown (`UC-*.md`), esegue il confronto
strutturale e semantico con le specifiche (con scoping per caso d'uso, controllo
attori, negazioni, vincoli di qualità e rilevamento `GOLD_PLATING`) e stampa la
dashboard deterministica delle discrepanze nel terminale:

```powershell
# 1. Importazione diagrammi XMI/Mermaid + documentazione UC opzionale in JSONL validato
python -m speccheck.cli import-diagrams `
  --input docs/diagrammi/xmi/eanci_dev.xmi `
  --docs docs/uc_markdown `
  --out bench/dev_imported_uc.jsonl

# 2. Flusso verticale completo: import -> verifica -> dashboard a terminale (+ JSON opzionale)
python -m speccheck.cli verify-uc-req `
  --input docs/diagrammi/xmi/eanci_dev.xmi `
  --docs docs/uc_markdown `
  --requirements dataset/eanci/benchmark/dev_requirements_anomalies.md `
  --truth dataset/eanci/benchmark/dev_anomalies_truth.json `
  --truth-field matched_reqs_anomalous `
  --out bench/uc_req_verify_anomalies.json

# 3. Riapertura della dashboard da un report JSON salvato
python -m speccheck.cli dashboard --report bench/uc_req_verify_anomalies.json
```

### Sidecar per OpenCode

Il flusso verticale è esposto come sidecar deterministico nella radice del repository:

- Script sidecar: `scripts/speccheck-sidecar.ps1` / `scripts/speccheck-sidecar.sh`
- Skill, command, tool e plugin OpenCode: `skills/speccheck-uc-req/SKILL.md`,
  `commands/speccheck-uc-req.md`, `tools/speccheck_uc_req.ts`,
  `plugins/speccheck.ts`
- Installazione nel progetto OpenCode (`.opencode/`): `scripts/install-opencode.ps1` /
  `scripts/install-opencode.sh`

Per provare l'integrazione in un clone del repository, dalla radice:

```powershell
.\scripts\install-opencode.ps1
$env:SPECCHECK_ROOT = (Get-Location).Path
opencode
```

In Bash:

```bash
bash scripts/install-opencode.sh
export SPECCHECK_ROOT="$(pwd)"
opencode
```

Nella sessione OpenCode eseguire `/speccheck-uc-req`: per impostazione
predefinita usa i requisiti `dev` con anomalie. Per ripetere entrambe le prove,
indicare al comando i percorsi relativi alla radice del repository:

```text
/speccheck-uc-req usa input prototype/docs/diagrammi/xmi/eanci_dev.xmi, docs prototype/docs/uc_markdown e requirements prototype/dataset/eanci/benchmark/dev_requirements_clean.md
/speccheck-uc-req usa input prototype/docs/diagrammi/xmi/eanci_dev.xmi, docs prototype/docs/uc_markdown e requirements prototype/dataset/eanci/benchmark/dev_requirements_anomalies.md
```

Per installare in un progetto OpenCode esterno, usare `.\scripts\install-opencode.ps1
-Target C:\percorso\progetto` in PowerShell oppure
`bash scripts/install-opencode.sh /percorso/progetto` in Bash; impostare poi
`SPECCHECK_ROOT` al percorso del clone SpecCheck prima di avviare OpenCode. Il
modello di conversazione (ad esempio un modello locale tramite Ollama) è
configurato in OpenCode; non sostituisce i modelli NLI/embedding opzionali
usati dalla pipeline Python.

### Verifica del PoC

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

L'importazione è stata eseguita sui 139 diagrammi XMI e sui 139 Mermaid
generati presenti nel repository. È stato aggiunto anche un test XMI con
namespace UML alternativo ed elementi tipizzati direttamente nei tag; non
sostituisce la prova su un file realmente esportato da un tool UML esterno.

La suite corrente riporta 28 test superati e 21 test d'integrazione saltati.
I 21 test richiedono i sorgenti eANCI originali tramite `EANCI_PATH`; i file
normalizzati versionati non li sostituiscono. Lo split `test` contiene 27 UC,
ma il repository non include per questi una specifica indipendente e una
ground truth: un run costruito dai requisiti derivati dagli stessi UC è solo
uno smoke test della pipeline, non una valutazione held-out.

Gli installer PowerShell/Bash e il sidecar sono stati provati; il wrapper Bash
è stato verificato anche sotto WSL. L'integrazione è stata eseguita con
OpenCode 2.3.0 e un modello locale Ollama (`qwen3-coder:30b`): skill, comando,
plugin e tool hanno invocato il sidecar sul benchmark `dev` pulito, con 11 casi
d'uso `COVERED` e un `PARTIAL` (`UC-EA-019.PRE01`), senza `CONTRADICTION`, UC
`MISSING` o requisiti non tracciati. È una prova funzionale del collegamento,
non una validazione generale della qualità del modello. Il modello Ollama
orchestra la chiamata OpenCode; non è il checkpoint NLI della pipeline.

Sono stati inoltre importati due esempi pubblici esterni: un XMI Papyrus con
6 casi d'uso e un diagramma Mermaid `usecase-beta` del
[progetto Service Ride](https://github.com/Service-Ride-Project/dokumen/blob/main/skpl/Use%20Case%20Diagram.mmd),
che ha prodotto 34 casi d'uso validi secondo lo schema. Queste prove coprono
due sintassi esterne, non la compatibilità con ogni tool UML.

## Limiti attuali

- Non esiste ancora il confronto requisiti↔codice (previsto nella fase successiva).
- L'NLI opzionale (`--nli-model`) viene applicato ai soli requisiti in-scope per
  evitare falsi conflitti su requisiti estranei, ma resta un segnale di supporto.
- Non sono disponibili diagrammi authored verificati nella cartella
  `docs/diagrammi/authored/`; i 139 diagrammi attualmente versionati sono
  quelli generati dal prototipo.

Per dettagli sulla provenienza e sui file del corpus, consultare
[`dataset/eanci/README.md`](dataset/eanci/README.md); per baseline e diagrammi,
vedere i rispettivi README nelle cartelle.