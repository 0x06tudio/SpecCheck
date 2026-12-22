# Manuale utente

> Bozza di lavoro: la versione per la consegna sarà redatta in LaTeX.
> Si riferisce al sidecar 0.2.0, protocollo 1.0.

## Installazione

Requisiti: Python 3.10+ e OpenCode. Dal clone di SpecCheck:

```bash
bash scripts/install-opencode.sh /percorso/progetto --venv --init
# PowerShell: .\scripts\install-opencode.ps1 -Target C:\percorso\progetto -Venv -Init
```

| Opzione | Effetto |
| :--- | :--- |
| `--global` | installa in `~/.config/opencode` per tutti i progetti |
| `--venv` | crea `.venv` nel clone di SpecCheck con le dipendenze di `requirements.txt` |
| `--init` | crea la configurazione nel progetto |
| `--uninstall` | rimuove i file installati |

L'installer copia `skills/`, `commands/`, `tools/` e `plugins/` in
`.opencode/` e scrive in `.opencode/speccheck.json` dove si trova il sidecar.

## Configurazione

`/speccheck-init` (o `init` da terminale) crea `.speccheck/config.json` con:
percorsi di casi d'uso e requisiti, lingua (`auto`, `it`, `en`), pattern degli
identificativi, alias degli attori e opzioni di verifica. Aggiunge anche ad
`AGENTS.md` le regole per l'agente.

## Formati di ingresso

- **Casi d'uso:** Mermaid (`.mmd`), PlantUML (`.puml`), XMI 2.x (`.xmi`),
  schede Markdown in italiano o inglese; immagini in via sperimentale (la
  skill le fa trascrivere in Mermaid). Diagramma e scheda dello stesso caso
  d'uso vengono fusi.
- **Requisiti:** Markdown, con l'identificativo nel titolo
  (`### RF-01 — Titolo`) o in una lista (`- **RF-01** — Titolo: testo`). Una
  riga `Fonte:` / `Source:` dichiara da quali casi d'uso deriva il requisito.

Esempi completi in `toy-projects/*/healthy/`.

## Comandi

| OpenCode | Sidecar | Cosa fa |
| :--- | :--- | :--- |
| `/speccheck-init` | `init` | crea configurazione e regole per l'agente |
| `/speccheck-ingest` | `ingest`, `lint`, `show` | acquisisce i casi d'uso (`.speccheck/ir.json`) e li controlla |
| `/speccheck-uc-req` | `verify-uc-req` | confronta casi d'uso e requisiti |
| `/speccheck-dashboard` | `verify-uc-req --out --html`, `dashboard` | salva e riapre i report |

Da terminale: `bash <SpecCheck>/scripts/speccheck-sidecar.sh <comando>` dalla
cartella del progetto. `export --out file.json` (IR) o `file.jsonl` (casi
d'uso) esporta quanto acquisito. Codici di uscita: 0 ok, 1 errore di input,
2 validazione fallita, 3 discrepanze (con `--fail-on-discrepancies`).

## Esiti

| Esito | Significato |
| :--- | :--- |
| `COVERED` | tutti gli obblighi del caso d'uso sono nei requisiti |
| `PARTIAL` | qualche passo, alternativa, condizione o vincolo è omesso |
| `CONTRADICTION` | un requisito contraddice il caso d'uso (attore invertito, obbligo negato) |
| `MISSING` | nessun requisito per il caso d'uso |
| `GOLD_PLATING` | requisito che nessun caso d'uso giustifica |
| `DANGLING_TRACE` | requisito che dichiara un caso d'uso inesistente |

Gli esiti vanno revisionati: indicano assenza o presenza di evidenza nel
testo, non una prova formale.
