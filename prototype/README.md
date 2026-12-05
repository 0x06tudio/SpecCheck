# Prototipo SpecCheck

Proof of Concept per l'ingestione e la normalizzazione dei casi d'uso eANCI,
la derivazione di requisiti, la verifica dei link verso il codice e la
generazione di diagrammi Mermaid. Questo prototipo valuta una pipeline lessicale
BM25: non implementa ancora il prodotto completo descritto nel README principale.

## Stato dei dati

Gli artefatti versionati contengono:

- 139 casi d'uso normalizzati e 835 requisiti derivati;
- 567 link gold, con 39 casi d'uso sorgente e 55 classi target;
- 139 diagrammi Mermaid generati;
- 16 warning di numerazione con buchi e 3 relazioni non risolte. Gli output
  conservano anche altri warning del parser, senza trasformarli in errori
  bloccanti.

La baseline BM25 è valutata sui 39 casi d'uso coperti dai link: P@5 0.5641,
R@5 0.2204, MRR 0.7128, Hit@1 0.5897 e Hit@5 0.8974. È un riferimento
lessicale inferiore, non un requisito del capitolato né una misura di
rilevamento delle anomalie.

## Requisiti e avvio rapido

Serve Python 3.12. Dalla cartella `prototype/`:

```powershell
python -m pip install -r requirements.txt
python scripts/check.py
python -m pytest -q
```

Il controllo e i test sugli artefatti versionati non richiedono i file eANCI
originali. I test d'integrazione in `tests/test_pipeline.py` vengono saltati se
la cartella dei sorgenti non è presente; per abilitarli, impostare `EANCI_PATH`
alla cartella esterna contenente `uc/`, `cc/`, `answer_req_code.xml` e
`AnswerSet.csv`:

```powershell
$env:EANCI_PATH = "C:\percorso\a\eANCI"
python -m pytest -q
```

Per rigenerare l'intera pipeline, sempre da `prototype/`:

```powershell
python -m speccheck.cli all --eanci "$env:EANCI_PATH"
python scripts/check.py
```

`all` aggiorna gli artefatti in `dataset/eanci/`, `docs/diagrammi/generated/`
e `bench/baseline.json`. Il dataset eANCI completo non è incluso nel repository:
una rigenerazione da zero richiede quindi l'accesso autorizzato ai file originali.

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

- I diagrammi sono solo Mermaid; non è implementato l'export XMI.
- La baseline è solo lessicale BM25: non c'è confronto semantico UC↔requisiti
  o requisiti↔codice, né rilevamento anomalie.
- Il prototipo non include dashboard, skills, tools o plugin.
- Mancano tre diagrammi authored: `UC-EA-001`, `UC-EA-022` e `UC-EA-030`.

Per dettagli sulla provenienza e sui file del corpus, consultare
[`dataset/eanci/README.md`](dataset/eanci/README.md); per baseline e diagrammi,
vedere i rispettivi README nelle cartelle.