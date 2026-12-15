---
description: Verifica la tracciabilità tra diagrammi UC (Mermaid/XMI/Markdown) e specifiche dei requisiti tramite il sidecar SpecCheck.
---

Esegui il flusso verticale SpecCheck UC -> Requisiti usando il tool `speccheck_uc_req` (oppure `scripts/speccheck-sidecar` con `verify-uc-req`).

Parametri ricevuti: `$ARGUMENTS`

Se l'utente non specifica percorsi espliciti, proponi o usa i percorsi del benchmark corrente:
- `input`: `prototype/docs/diagrammi/xmi/eanci_dev.xmi`
- `docs`: `prototype/docs/uc_markdown`
- `requirements`: `prototype/dataset/eanci/benchmark/dev_requirements_anomalies.md`

Restituisci integralmente la dashboard delle discrepanze prodotta dal sidecar e riassumi i punti critici rilevati (`CONTRADICTION`, `PARTIAL`, `MISSING`, `GOLD_PLATING`).
