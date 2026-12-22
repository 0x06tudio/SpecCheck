# Manuale di estensione

> Bozza di lavoro: la versione per la consegna sarà redatta in LaTeX.

Principio: l'LLM (skill e comandi) orchestra, il **sidecar** esegue tutto ciò
che deve essere ripetibile e testabile. La mappa dei moduli è in
[`sidecar/README.md`](../sidecar/README.md), quella dei test in
[`tests/README.md`](../tests/README.md).

## Aggiungere un formato di casi d'uso

1. In `sidecar/ingest/diagrams.py` scrivere `parse_<formato>_diagram(text, source_path, base_dir)`
   che restituisca un `ParsedDiagram`, costruendo i record con `_assemble()` o `_base_record()`.
2. Registrare l'estensione in `SUPPORTED_SUFFIXES` e in `_parse_file()`.
3. Indicare la provenienza (`format`, `extraction_method`, `confidence`) e, per un formato
   nuovo, aggiungerlo agli `enum` di `sidecar/schema/*.schema.json`.
4. Aggiungere a `tests/test_ingest.py` un esempio valido e uno con errore di sintassi.

## Aggiungere una lingua

Creare un `Lexicon` in `sidecar/lang/lexicon.py` (stopword, suffissi dello stemmer,
sinonimi, marcatori di negazione e omissione, guardie, conferme, unicità, modelli per gli
attori) e registrarlo in `LEXICONS`. Il motore di verifica non va toccato.

## Aggiungere o modificare una regola di verifica

Le regole sono in `sidecar/compare/verify.py`: `_evaluate_obligation` (per obbligo),
`_check_actor_conflicts` e `_check_clause_negation_conflicts` (per caso d'uso). Una regola
usa solo concetti del lessico e del modello acquisito, mai parole di un progetto
(`test_sidecar_has_no_project_specific_vocabulary` lo controlla), e deve lasciare invariati
gli esiti di `tests/test_toy_projects.py`.

## Aggiungere un tool OpenCode

1. Implementare il comando in `sidecar/cli.py`, con `--format json` e codici di uscita coerenti.
2. Aggiungere una voce all'array `TOOLS` di `plugins/speccheck.ts`.
3. Descriverne l'uso nella skill pertinente (`skills/*/SKILL.md`) ed eventualmente in un comando.

Una modifica incompatibile dei contratti dati richiede di aumentare la versione maggiore di
`PROTOCOL_VERSION` (`sidecar/__init__.py`) e `SUPPORTED_PROTOCOL_MAJOR` nel plugin.

## Aggiungere un toy project

Creare `toy-projects/<nome>/` con `healthy/`, `trimmed/` e `benchmark/truth.json` come
negli esistenti e aggiungere il nome a `PROJECTS` in `tests/test_toy_projects.py`.
