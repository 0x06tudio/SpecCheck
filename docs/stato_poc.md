# Stato del Proof of Concept

> Bozza di lavoro (RTB). Confronta il PoC con gli obiettivi concordati con il
> proponente e con le metriche del Piano di Qualifica.

## Obiettivi concordati

| Obiettivo | Stato | Dove |
| :--- | :---: | :--- |
| Architettura *sidecar* testabile e installazione unificata per OpenCode | ✅ | `sidecar/cli.py` (CLI one-shot, codici di uscita, handshake `version`), `plugins/`, `scripts/install-opencode.*` |
| Ingestion e parsing di diagrammi dei casi d'uso (Mermaid/XMI) e specifiche | ✅ | `sidecar/ingest/` (anche PlantUML e schede Markdown), IR validata da JSON Schema |
| Algoritmi deterministici e semantici di confronto UC ↔ requisiti | ✅ | `sidecar/compare/verify.py`; retrieval ibrido e NLI opzionali, `sidecar/experiments.py` |
| Collaudo su un progetto esistente con report a terminale | ✅ | `toy-projects/eanci` e `toy-projects/itrust`, versioni sana e mozzata; dashboard a terminale e HTML |

## Requisiti del capitolato

| Requisito | Stato |
| :--- | :--- |
| Lettura di diagrammi, schede dei casi d'uso e specifiche dei requisiti | ✅ (immagini: sperimentale, tramite skill) |
| Confronto UC ↔ requisiti e segnalazione delle non coincidenze | ✅ |
| Lettura del codice e confronto requisiti ↔ codice | MVP (presente solo la baseline BM25 UC → codice su eANCI) |
| Dashboard dello stato di realizzazione | ✅ per UC → requisiti; HTML come anticipo della dashboard grafica |
| Pacchetto unico installabile, test automatici, manuali | ✅ (manuali in bozza) |

## Collaudo

| Progetto e variante | Esiti per UC corretti | Gold plating | Tracce pendenti |
| :--- | :---: | :--- | :--- |
| eANCI `healthy` | 11/12 | — | — |
| eANCI `trimmed` | 10/11 | RF-DEV-02 | — |
| eANCI `anomalous` | 12/12 | RF-GP-01, RNF-GP-02 | — |
| iTrust `healthy` | 8/8 | — | — |
| iTrust `trimmed` | 7/7 | — | FR-08 |
| iTrust `anomalous` | 8/8 | FR-90 | FR-91 |

L'unico errore è `UC-EA-019` (precondizione non riportata nei requisiti,
segnalata `PARTIAL`). Gold plating e tracce pendenti sono tutti quelli attesi.

## Metriche (Piano di Qualifica)

| Codice | Metrica | Soglia | Misurato |
| :--- | :--- | :---: | :--- |
| MPD-01 | Validità IR rispetto allo schema | 100% | 100% (139 UC eANCI, 8 iTrust) |
| MPD-02 | Hit@5 retrieval UC → codice | ≥ 85% | 89,74% (BM25, eANCI) |
| MPD-03 | MRR retrieval UC → codice | ≥ 0,65 | 0,7128 |
| MPD-04 | Precision anomalie UC ↔ requisiti | ≥ 80% | 88,2% (15 UC anomali individuati su 17 segnalati, tutte le varianti) |
| MPD-05 | Recall anomalie UC ↔ requisiti | ≥ 80% | 100% (15/15) |
| MPD-06 | Ripetibilità | 100% | 100% (dataset rigenerato identico byte per byte) |

"Anomalo" è ogni esito diverso da `COVERED`. Le regole sono state messe a punto
su questi progetti: i numeri mostrano fattibilità e portabilità, non la
capacità di generalizzare.

## Lavoro per l'MVP

1. Confronto requisiti → codice (analisi statica e LLM), partendo da
   `toy-projects/eanci/benchmark/code_truth.json` e dalla baseline BM25.
2. Valutazione su dati non usati per mettere a punto le regole (split `test` di eANCI).
3. Prove con modelli locali; lettura PDF e copertura del codice non tracciato (opzionali).
