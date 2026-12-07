# Diagrammi dei casi d'uso

Questa cartella separa le fonti di riferimento manuali dagli output del
generatore:

- `authored/` contiene i diagrammi scritti a mano, usati come ground truth per
  le metriche.
- `generated/` contiene i 139 diagrammi Mermaid generati da
  `dataset/eanci/uc_valid.jsonl`. Sono output del prototipo, non ground truth e
  non fanno parte delle metriche sui diagrammi authored.

Per rigenerare i diagrammi, dalla cartella `prototype/`:

```powershell
python -m speccheck.cli diagram
```

Il comando scrive in `docs/diagrammi/generated/` usando i record validi
versionati. Per rigenerare prima l'intero dataset e gli output, seguire le
istruzioni in [`../../README.md`](../../README.md).