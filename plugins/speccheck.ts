// SpecCheck — plugin OpenCode (API V2: Plugin.define / ctx.tool.transform).
//
// Il plugin è volutamente sottile: registra i tool deterministici e delega tutto
// il lavoro al sidecar Python (`python -m speccheck.cli`). I percorsi passati
// dall'agente sono risolti rispetto alla cartella del progetto analizzato
// (ctx.location.directory), dove vive anche `.speccheck/config.json`.
import { Plugin } from "@opencode/plugin"
import { execFile } from "node:child_process"
import { existsSync, readFileSync } from "node:fs"
import path from "node:path"
import { fileURLToPath } from "node:url"
import { promisify } from "node:util"

const execFileAsync = promisify(execFile)
const SUPPORTED_PROTOCOL_MAJOR = "1"

type JsonSchema = Record<string, unknown>
type ToolArgs = Record<string, unknown>

interface SidecarResult {
  code: number
  stdout: string
  stderr: string
}

function isRecord(value: unknown): value is ToolArgs {
  return typeof value === "object" && value !== null && !Array.isArray(value)
}

function optionalString(args: ToolArgs, key: string): string | undefined {
  const value = args[key]
  if (value === undefined || value === null || value === "") return undefined
  if (typeof value !== "string") throw new Error(`${key} deve essere una stringa`)
  return value
}

function optionalBoolean(args: ToolArgs, key: string): boolean {
  const value = args[key]
  if (value === undefined || value === null) return false
  if (typeof value !== "boolean") throw new Error(`${key} deve essere un booleano`)
  return value
}

function isSpecCheckRoot(candidate: string | undefined): candidate is string {
  return !!candidate && existsSync(path.join(candidate, "prototype", "speccheck", "cli.py"))
}

/**
 * Radice del repository SpecCheck. Ordine: puntatore scritto dall'installer nel
 * progetto (.opencode/speccheck.json), puntatore accanto al plugin (installazione
 * globale), variabile SPECCHECK_ROOT, progetto stesso. Il puntatore ha la
 * precedenza perché una variabile d'ambiente rimasta da installazioni precedenti
 * non deve far usare una copia obsoleta del sidecar.
 */
function resolveSpecCheckRootWithSource(projectDir: string): { root: string; source: string } {
  const pointers: string[] = [path.join(projectDir, ".opencode", "speccheck.json")]
  try {
    pointers.push(path.join(path.dirname(fileURLToPath(import.meta.url)), "..", "speccheck.json"))
  } catch {
    // import.meta.url non disponibile: si usa solo il puntatore del progetto
  }
  for (const file of pointers) {
    if (!existsSync(file)) continue
    try {
      const data = JSON.parse(readFileSync(file, "utf8")) as { root?: string }
      if (isSpecCheckRoot(data.root)) return { root: path.resolve(data.root), source: file }
    } catch {
      // file malformato: si prova il candidato successivo
    }
  }
  const fromEnv = process.env.SPECCHECK_ROOT
  if (fromEnv) {
    if (!isSpecCheckRoot(fromEnv)) {
      throw new Error(`SPECCHECK_ROOT non punta a un repository SpecCheck: ${fromEnv}`)
    }
    return { root: path.resolve(fromEnv), source: "variabile SPECCHECK_ROOT" }
  }
  if (isSpecCheckRoot(projectDir)) return { root: projectDir, source: "cartella del progetto" }
  throw new Error(
    "SpecCheck non trovato: eseguire scripts/install-opencode (che scrive .opencode/speccheck.json) " +
      "oppure impostare SPECCHECK_ROOT",
  )
}

function resolveSpecCheckRoot(projectDir: string): string {
  return resolveSpecCheckRootWithSource(projectDir).root
}

function resolvePython(repoRoot: string): string {
  const winVenv = path.join(repoRoot, ".venv", "Scripts", "python.exe")
  if (existsSync(winVenv)) return winVenv
  const unixVenv = path.join(repoRoot, ".venv", "bin", "python")
  if (existsSync(unixVenv)) return unixVenv
  return process.platform === "win32" ? "python" : "python3"
}

async function runSidecar(projectDir: string, cliArgs: string[]): Promise<SidecarResult> {
  const repoRoot = resolveSpecCheckRoot(projectDir)
  const prototypeDir = path.join(repoRoot, "prototype")
  const env = {
    ...process.env,
    PYTHONPATH: [prototypeDir, process.env.PYTHONPATH].filter(Boolean).join(path.delimiter),
    PYTHONIOENCODING: "utf-8",
  }
  try {
    const { stdout, stderr } = await execFileAsync(
      resolvePython(repoRoot),
      ["-m", "speccheck.cli", ...cliArgs],
      { cwd: projectDir, env, maxBuffer: 20 * 1024 * 1024, timeout: 10 * 60 * 1000 },
    )
    return { code: 0, stdout, stderr }
  } catch (error) {
    const failure = error as { code?: number | string; stdout?: string; stderr?: string; message?: string }
    if (typeof failure.code === "number") {
      // 2 = validazione fallita, 3 = discrepanze: l'output resta significativo
      return { code: failure.code, stdout: failure.stdout ?? "", stderr: failure.stderr ?? "" }
    }
    throw new Error(`Impossibile avviare il sidecar SpecCheck: ${failure.message ?? String(error)}`)
  }
}

let handshakeDone = false

async function ensureCompatible(projectDir: string): Promise<void> {
  if (handshakeDone) return
  const { root: repoRoot, source } = resolveSpecCheckRootWithSource(projectDir)
  const result = await runSidecar(projectDir, ["version"])
  let info: { protocol?: string; version?: string } = {}
  try {
    info = JSON.parse(result.stdout.trim() || "{}")
  } catch {
    info = {}
  }
  if (result.code !== 0 || !info.protocol) {
    const detail = result.stderr.trim().split("\n").slice(-6).join("\n")
    throw new Error(
      `Il sidecar SpecCheck non risponde (SpecCheck: ${repoRoot}, da ${source}; ` +
        `python: ${resolvePython(repoRoot)}; uscita ${result.code}).\n` +
        (detail ? `${detail}\n` : "") +
        (detail.includes("invalid choice: 'version'")
          ? "La copia di SpecCheck indicata è di una versione precedente: rieseguire l'installer dalla repo aggiornata."
          : "Suggerimento: rieseguire scripts/install-opencode con --venv per installare le dipendenze Python."),
    )
  }
  if (info.protocol.split(".")[0] !== SUPPORTED_PROTOCOL_MAJOR) {
    throw new Error(
      `Versione del protocollo sidecar non compatibile (${info.protocol}); atteso ${SUPPORTED_PROTOCOL_MAJOR}.x`,
    )
  }
  handshakeDone = true
}

function format(result: SidecarResult): string {
  const exitNote: Record<number, string> = {
    0: "",
    1: "\n[speccheck] errore di input (vedi messaggio)",
    2: "\n[speccheck] validazione non superata",
    3: "\n[speccheck] discrepanze rilevate",
  }
  const stderr = result.stderr.trim() ? `\n[stderr]\n${result.stderr.trim()}` : ""
  return `${result.stdout}${stderr}${exitNote[result.code] ?? ""}`
}

interface ToolSpec {
  name: string
  description: string
  properties: Record<string, JsonSchema>
  build: (args: ToolArgs) => string[]
}

const TOOLS: ToolSpec[] = [
  {
    name: "speccheck_init",
    description:
      "Inizializza SpecCheck nel progetto corrente: crea .speccheck/config.json (percorsi di casi d'uso e requisiti, lingua, pattern degli ID) e il blocco di regole in AGENTS.md.",
    properties: {
      use_cases: { type: "string", description: "File o cartella dei casi d'uso (diagrammi e schede)" },
      requirements: { type: "string", description: "File o cartella Markdown dei requisiti" },
      docs: { type: "string", description: "Cartella opzionale con schede UC Markdown" },
      language: { type: "string", enum: ["auto", "it", "en"] },
      force: { type: "boolean", description: "Sovrascrive una configurazione esistente (chiedere conferma all'utente)" },
    },
    build: (args) => {
      const cli = ["init"]
      const map: Array<[string, string]> = [["use_cases", "--use-cases"], ["requirements", "--requirements"], ["docs", "--docs"], ["language", "--language"]]
      for (const [key, flag] of map) {
        const value = optionalString(args, key)
        if (value) cli.push(flag, value)
      }
      if (optionalBoolean(args, "force")) cli.push("--force")
      return cli
    },
  },
  {
    name: "speccheck_parse_artifacts",
    description:
      "Acquisisce in modo deterministico diagrammi dei casi d'uso (Mermaid .mmd, PlantUML .puml, XMI) e schede UC Markdown, valida lo schema e salva la rappresentazione intermedia in .speccheck/ir.json (aggiornamento incrementale via checksum). Restituisce un riepilogo JSON.",
    properties: {
      input: { type: "string", description: "File o cartella sorgente (default: paths.use_cases della config)" },
      docs: { type: "string", description: "Cartella opzionale di schede UC Markdown di arricchimento" },
      out: { type: "string", description: "Percorso dell'IR (default: .speccheck/ir.json)" },
    },
    build: (args) => {
      const cli = ["ingest", "--format", "json"]
      for (const key of ["input", "docs", "out"]) {
        const value = optionalString(args, key)
        if (value) cli.push(`--${key}`, value)
      }
      return cli
    },
  },
  {
    name: "speccheck_lint",
    description:
      "Controlla completezza e coerenza del modello dei casi d'uso (attori, scenari, pre/postcondizioni, cicli include/generalizzazione, riferimenti pendenti) e possibili prompt injection nelle specifiche.",
    properties: {
      input: { type: "string", description: "Sorgente UC da acquisire al volo (default: IR salvata)" },
    },
    build: (args) => {
      const cli = ["lint"]
      const input = optionalString(args, "input")
      if (input) cli.push("--input", input)
      return cli
    },
  },
  {
    name: "speccheck_show",
    description: "Mostra attori, casi d'uso e relazioni acquisiti, oppure il dettaglio di un singolo caso d'uso.",
    properties: {
      id: { type: "string", description: "Identificativo del caso d'uso da ispezionare" },
    },
    build: (args) => {
      const cli = ["show"]
      const id = optionalString(args, "id")
      if (id) cli.push("--id", id)
      return cli
    },
  },
  {
    name: "speccheck_uc_req",
    description:
      "Verifica che i casi d'uso siano riportati correttamente nelle specifiche dei requisiti e restituisce la dashboard delle discrepanze (COVERED, PARTIAL, CONTRADICTION, MISSING, GOLD_PLATING, DANGLING_TRACE).",
    properties: {
      input: { type: "string", description: "Sorgente UC (.mmd, .puml, .xmi, .md, .jsonl o cartella); default da config" },
      requirements: { type: "string", description: "File o cartella Markdown dei requisiti; default da config" },
      docs: { type: "string", description: "Cartella opzionale con schede UC Markdown" },
      out: { type: "string", description: "Percorso JSON opzionale del report" },
      html: { type: "string", description: "Percorso opzionale del report HTML autocontenuto" },
      format: { type: "string", enum: ["terminal", "json", "both"], description: "Formato (default terminal)" },
      no_declared_traces: { type: "boolean", description: "Ignora le righe Fonte/Source e usa solo il tracciamento inferito" },
    },
    build: (args) => {
      const cli = ["verify-uc-req", "--format", optionalString(args, "format") ?? "terminal", "--no-color"]
      for (const key of ["input", "requirements", "docs", "out", "html"]) {
        const value = optionalString(args, key)
        if (value) cli.push(`--${key}`, value)
      }
      if (optionalBoolean(args, "no_declared_traces")) cli.push("--no-declared-traces")
      return cli
    },
  },
]

export default Plugin.define({
  id: "speccheck",
  async setup(ctx) {
    const projectDir = ctx.location.directory
    await ctx.tool.transform((editor) => {
      for (const spec of TOOLS) {
        editor.add({
          name: spec.name,
          description: spec.description,
          options: { codemode: false },
          input: {
            type: "object",
            properties: spec.properties,
            required: [],
            additionalProperties: false,
          },
          execute: async (value: unknown) => {
            const args = isRecord(value) ? value : {}
            await ensureCompatible(projectDir)
            return { content: format(await runSidecar(projectDir, spec.build(args))) }
          },
        })
      }
    })
  },
})
