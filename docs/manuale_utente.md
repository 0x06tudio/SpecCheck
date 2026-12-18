# Manuale utente — SpecCheck (PoC)

Questo manuale descrive come installare SpecCheck in un progetto qualsiasi e
come usarlo da OpenCode o da terminale. Si riferisce alla versione 0.2.0 del
sidecar (protocollo 1.0).

## 1. Requisiti

- Python 3.10 o superiore (consigliato 3.12);
- OpenCode (per l'uso tramite agente);
- dipendenze Python minime: `prototype/requirements.txt` (l'installer con
  `--venv` le installa in un ambiente dedicato).

Opzionali, per il confronto semantico sperimentale: `torch`,
`transformers`, `sentence-transformers` (vedi `prototype/README.md`).

## 2. Installazione

Dal clone di SpecCheck:

```bash
bash scripts/install-opencode.sh /percorso/progetto --venv --init
```

```powershell
.\scripts\install-opencode.ps1 -Target C:\percorso\progetto -Venv -Init
```

| Opzione | Effetto |
| --- | --- |
| *(cartella)* / `-Target` | progetto di destinazione (default: cartella corrente) |
| `--global` / `-Global` | installa in `~/.config/opencode` per tutti i progetti |
| `--venv` / `-Venv` | crea `.venv` nel clone di SpecCheck e installa le dipendenze |
| `--init` / `-Init` | esegue `speccheck init` nel progetto |
| `--uninstall` / `-Uninstall` | rimuove i file SpecCheck installati |

L'installer copia skill, comandi, tool e plugin in `.opencode/` e scrive
`.opencode/speccheck.json` con il percorso del sidecar, quindi non serve
impostare variabili d'ambiente (resta possibile forzare `SPECCHECK_ROOT`).

## 3. Configurazione del progetto

`speccheck init` (o `/speccheck-init`) crea `.speccheck/config.json`:

```json
{
  "project": {"name": "Il mio progetto", "language": "auto"},
  "paths": {
    "use_cases": "docs/use_cases",
    "docs": null,
    "requirements": "docs/requirements",
    "workspace": ".speccheck"
  },
  "ids": {
    "use_case": "\\bUC[-_]?(?:[A-Z]{1,8}[-_])?\\d{1,4}(?:\\.\\d{1,3})*(?:[A-Z]\\d{1,3})?\\b",
    "requirement": "(?!UC[-_\\d])[A-Z][A-Z0-9]*(?:[-_.][A-Z0-9]+)*"
  },
  "actors": {"aliases": {"hcp": ["health care professional"]}},
  "verification": {"use_declared_traces": true, "nli_threshold": 0.7,
                   "fail_on": ["CONTRADICTION", "MISSING", "PARTIAL", "GOLD_PLATING", "DANGLING_TRACE"]}
}
```

- `language`: `auto` (rilevata dai documenti), `it` o `en`;
- `ids`: espressioni regolari degli identificativi; i default accettano
  `UC-01`, `UC1`, `UC-EA-001`, `UC_3.2` e `RF-01`, `FR-1`, `NFR-02`, `REQ-AUTH-3`;
- `actors.aliases`: sinonimi con cui la specifica può nominare un attore.

`init` aggiunge anche ad `AGENTS.md` un blocco delimitato
(`<!-- speccheck:begin -->`) con le regole per l'agente; rieseguirlo con
`--force` aggiorna il blocco senza duplicarlo.

## 4. Formati di ingresso

### Casi d'uso

| Formato | Esempio |
| --- | --- |
| Mermaid (`.mmd`, blocchi ```` ```mermaid ```` in Markdown) | `ACT_CLIENTE([Cliente])`, `UC1(UC-01 Effettua ordine)`, `ACT_CLIENTE --> UC1`, `UC1 -.->|include| UC2`, `A -->|generalizza| B`; supportata anche la sintassi `usecase-beta` |
| PlantUML (`.puml`, `.plantuml`) | `actor "Cliente" as C`, `usecase "UC-01 Ordina" as U1`, `C --> U1`, `U1 ..> U2 : <<include>>`, `C2 --|> C` |
| XMI 2.x (`.xmi`) | export di tool UML (Papyrus, Enterprise Architect, …) |
| Scheda Markdown (`.md`) | vedi sotto |
| Immagine (`.png`, `.jpg`) | sperimentale: la skill `speccheck-ingest` fa trascrivere il diagramma al modello in un `.mmd` marcato `extraction=vlm` |

Scheda Markdown (italiano o inglese: *Actors*, *Preconditions*, *Main flow*,
*Alternative flows*, *Postconditions*, *Quality requirements*):

```markdown
# UC-01 — Effettua ordine

## Attori
- **Principali:** Cliente
- **Secondari:** nessuno

## Precondizioni
- Il cliente è autenticato.

## Flusso principale
1. **[ACT-CLIENTE]** Il cliente seleziona i prodotti e conferma l'ordine.
2. **[SISTEMA]** Il sistema registra l'ordine e invia una e-mail di conferma.

## Flussi alternativi
- **E1**: Il prodotto non è disponibile: il sistema avvisa il cliente.

## Postcondizioni
- L'ordine è registrato.

## Requisiti di qualità
- `QR-01` `[performance]`: La conferma arriva entro 5 secondi.
```

Una cartella può contenere insieme diagrammi e schede: SpecCheck li fonde per
identificativo (il diagramma fornisce attori e relazioni, la scheda il testo).

### Requisiti

```markdown
### RF-01 — Inserimento ordine
Un cliente autenticato deve poter selezionare i prodotti, confermare l'ordine…
- **Fonte:** UC-01
- **Priorità:** Obbligatorio
```

Sono accettati anche `## FR-1: Title`, `- **RF-01** — Titolo: testo`, file
singolo o cartella. Le righe `Fonte:`/`Source:` dichiarano il tracciamento
(consigliato); in loro assenza SpecCheck lo inferisce.

## 5. Comandi

| OpenCode | Sidecar | Cosa fa |
| --- | --- | --- |
| `/speccheck-init` | `init` | crea configurazione e regole AGENTS.md |
| `/speccheck-ingest` | `ingest`, `lint`, `show` | acquisisce i casi d'uso nell'IR (`.speccheck/ir.json`) e la controlla |
| `/speccheck-uc-req` | `verify-uc-req` | confronto casi d'uso → requisiti e dashboard |
| `/speccheck-dashboard` | `verify-uc-req --out … --html …`, `dashboard` | report JSON/HTML persistenti |

Il sidecar si invoca con `scripts/speccheck-sidecar.sh <comando>` (o `.ps1`)
dalla cartella del progetto. Opzioni principali di `verify-uc-req`:
`--input`, `--docs`, `--requirements` (default dalla configurazione),
`--out report.json`, `--html report.html`, `--format terminal|json|both`,
`--no-declared-traces`, `--fail-on-discrepancies` (uscita 3 in presenza di
esiti indicati in `fail_on`, utile in CI).

Codici di uscita: `0` ok, `1` errore di input, `2` validazione non superata,
`3` discrepanze. Con `--format json` gli errori sono restituiti come
`{"status": "error", "code": "E_…", "message": "…"}`.

## 6. Leggere la dashboard

- **Stato di avanzamento**: UC rilevati nelle specifiche, UC coperti
  integralmente, requisiti giustificati da almeno un UC.
- **Esiti per caso d'uso**: `COVERED` (tutti gli obblighi coperti), `PARTIAL`
  (passi, alternative, guardie, pre/postcondizioni o vincoli di qualità
  omessi), `CONTRADICTION` (attore invertito/escluso, obbligo negato),
  `MISSING` (nessun requisito). `(D)` indica un collegamento dichiarato.
- **Requisiti**: `GOLD_PLATING` (nessun caso d'uso lo giustifica),
  `DANGLING_TRACE` (dichiara un caso d'uso inesistente).
- **Avvisi**: `SUSPICIOUS_TRACE`, `UNDECLARED_TRACE`, `PROMPT_INJECTION`,
  file scartati in acquisizione.

Gli esiti sono segnali da revisionare: `MISSING`/`PARTIAL` indicano assenza di
evidenza nel testo associato, non una prova formale.

## 7. Limiti noti del PoC

- verifica requisiti → codice non ancora disponibile (MVP);
- lingue supportate: italiano e inglese;
- la lettura di PDF (requisito opzionale) non è implementata;
- l'acquisizione da immagini dipende dal modello e va sempre verificata.
