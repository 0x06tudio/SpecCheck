# Dataset eANCI

## Provenienza e uso

Il corpus eANCI comprende casi d'uso e artefatti di codice, con collegamenti
gold tra casi d'uso e classi. La fonte è il dataset eANCI descritto da
Gethers et al. (2011); l'uso del materiale nel progetto è stato approvato
formalmente dal committente.

Il repository contiene gli artefatti normalizzati e derivati, gli hash e i
percorsi relativi riportati nel manifest, gli override manuali e gli output
della valutazione. Non contiene il corpus originale `raw/`, i file `cc/`, né
gli input esterni XML/CSV. La stringa `source` nel manifest identifica il
corpus (`eANCI`), non il percorso locale usato durante la generazione. I file
originali vanno conservati separatamente e non aggiunti al repository.

## Rigenerazione

La copia dei dati originali deve avere questa struttura:

```text
eANCI/
├── uc/
├── cc/
├── answer_req_code.xml
└── AnswerSet.csv
```

Da `prototype/`, impostare `EANCI_PATH` alla cartella autorizzata ed eseguire:

```powershell
$env:EANCI_PATH = "C:\percorso\a\eANCI"
python -m speccheck.datasets.eanci all --eanci "$env:EANCI_PATH"
python scripts/check.py
```

La pipeline di preparazione del dataset è separata dal prodotto
(`speccheck/datasets/eanci/`); per compatibilità resta disponibile anche
`python -m speccheck.cli all --eanci ...`. Il comando `all` rigenera ingestione, normalizzazione, validazione, requisiti,
link, split e diagrammi, oltre alla baseline. La CLI registra nel manifest la
fonte come `eANCI (dataset esterno)`, senza includere il percorso locale. Per
l'installazione e i test
portabili, vedere [`../../README.md`](../../README.md).

## Inventario e note

| Artefatto | Quantità |
| --- | ---: |
| Casi d'uso | 139 |
| Casi d'uso validi | 139 |
| Requisiti derivati | 876 |
| Link gold | 567 (39 sorgenti, 55 target) |
| Override manuali | 33 |
| Diagrammi generati | 139 |

`manual_review.json` è vuoto: nessun caso d'uso rimane bloccato da errori di
normalizzazione. `issues.json` conserva i warning rilevati, inclusi 2 relazioni
non risolte e altri segnali del parser; non sono correzioni automatiche né link
verificati.
Gli override sono interventi minimi e tracciati, limitati ai campi descritti in
[`overrides/README.md`](overrides/README.md). Non alterare gli output per far
passare `scripts/check.py`: se i dati cambiano intenzionalmente, aggiornare i
controlli e motivare la variazione.

Per le regole e la forma normalizzata dei record vedere
[`../../speccheck/schema/uc.schema.json`](../../speccheck/schema/uc.schema.json).