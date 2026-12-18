# Esempio di progetto esterno: eANCI (sottoinsieme `dev`)

Vista "da progetto esterno" del toy project eANCI, con la **stessa struttura
di `examples/itrust/`**: così i due collaudi si eseguono con gli stessi comandi
e la stessa configurazione.

I file sono una copia dei 12 casi d'uso dello split `dev`, generati dalla
pipeline di preparazione del dataset (`python -m speccheck.datasets.eanci`):

| File dell'esempio | Origine nel dataset |
| --- | --- |
| `docs/use_cases/eanci_dev.xmi` | `docs/diagrammi/xmi/eanci_dev.xmi` |
| `docs/use_cases/UC-EA-*.md` | `docs/uc_markdown/` (solo i 12 UC `dev`) |
| `docs/requirements/requirements.md` | `dataset/eanci/benchmark/dev_requirements_clean.md` |
| `benchmark/requirements_anomalies.md` | `dataset/eanci/benchmark/dev_requirements_anomalies.md` |
| `benchmark/truth.json` | `dataset/eanci/benchmark/dev_anomalies_truth.json` (percorsi adattati) |

Il test `test_eanci_example_is_in_sync_with_dataset` garantisce che la copia
resti identica al dataset: se si rigenera il dataset, va aggiornata anche qui.

## Prova rapida

```bash
cd prototype/examples/eanci
export PYTHONPATH=../..            # PowerShell: $env:PYTHONPATH = "..\.."
python -m speccheck.cli ingest     # 13 file, 12 casi d'uso (XMI + schede fuse)
python -m speccheck.cli lint       # 0 errori; avvisi sui casi d'uso inclusi fuori dal sottoinsieme
python -m speccheck.cli verify-uc-req      # specifica pulita: 11 COVERED, 1 PARTIAL (UC-EA-019)
python -m speccheck.cli verify-uc-req --requirements benchmark/requirements_anomalies.md \
  --truth benchmark/truth.json --truth-field matched_reqs_anomalous
```

Esito atteso con anomalie: `COVERED=6`, `PARTIAL=3`, `CONTRADICTION=2`,
`MISSING=1`, 2 `GOLD_PLATING`, accuracy 100%.
