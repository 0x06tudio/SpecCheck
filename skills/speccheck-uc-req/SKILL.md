---
name: speccheck-uc-req
description: Verifica deterministica della tracciabilità Casi d'Uso (Mermaid, XMI, Markdown) verso le Specifiche dei Requisiti tramite il sidecar SpecCheck.
license: MIT
compatibility: opencode
---

# SpecCheck — Verifica UC → Requisiti

Usa questa skill quando l'utente chiede di controllare se i casi d'uso (diagrammi Mermaid `.mmd`, modelli UML/XMI `.xmi` o schede UC Markdown) sono coperti dalle specifiche dei requisiti e di evidenziare eventuali discrepanze.

## Regole operative

1. **Non stimare la copertura a occhio:** delega sempre l'importazione, il confronto e la rilevazione delle discrepanze al sidecar deterministico tramite il tool `speccheck_uc_req` (oppure eseguendo `scripts/speccheck-sidecar.ps1` / `scripts/speccheck-sidecar.sh` con il sottocomando `verify-uc-req`).
2. **Solo verifica, nessuna modifica ai requisiti o al codice:** SpecCheck segnala omissioni (`PARTIAL`, `MISSING`), contraddizioni (`CONTRADICTION`) e requisiti non tracciati (`GOLD_PLATING`), senza alterare gli artefatti sorgente.
3. **Input supportati:**
   - `--input`: file o cartella `.mmd`, `.xmi`, `.md` oppure `.jsonl` normalizzato;
   - `--docs` (opzionale): cartella con schede testuali `UC-*.md` per arricchire diagrammi `.mmd`/`.xmi`;
   - `--requirements`: file Markdown dei requisiti (`### RF-... — Titolo` / `### RNF-... — Titolo`).

## Flusso consigliato

1. Esegui `speccheck_uc_req` con `input`, `requirements` ed eventuale `docs`.
2. Mostra all'utente la dashboard a terminale prodotta dal sidecar, evidenziando:
   - casi d'uso in `CONTRADICTION` (inversione o esclusione di attori, negazione di obblighi);
   - casi d'uso in `PARTIAL` o `MISSING` (passaggi, guardie o vincoli di qualità omessi);
   - eventuali requisiti `GOLD_PLATING` non collegati ad alcun caso d'uso.
3. Se serve un report persistente su disco, specifica `out` (es. `bench/uc_req_verify.json`) e usa `dashboard --report <file>` per rileggerlo.
