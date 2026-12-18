// SpecCheck — tool per OpenCode V1 (compatibilità con `.opencode/tools/`).
// Su OpenCode V2 gli stessi tool sono registrati dal plugin `plugins/speccheck.ts`.
import { tool } from "@opencode-ai/plugin"
import { execFile } from "node:child_process"
import { existsSync, readFileSync } from "node:fs"
import path from "node:path"
import { promisify } from "node:util"

const execFileAsync = promisify(execFile)

function isSpecCheckRoot(candidate: string | undefined): candidate is string {
  return !!candidate && existsSync(path.join(candidate, "prototype", "speccheck", "cli.py"))
}

function resolveSpecCheckRoot(projectDir: string): string {
  const config = path.join(projectDir, ".opencode", "speccheck.json")
  if (existsSync(config)) {
    const data = JSON.parse(readFileSync(config, "utf8")) as { root?: string }
    if (isSpecCheckRoot(data.root)) return path.resolve(data.root)
  }
  const fromEnv = process.env.SPECCHECK_ROOT
  if (isSpecCheckRoot(fromEnv)) return path.resolve(fromEnv)
  if (isSpecCheckRoot(projectDir)) return projectDir
  throw new Error("SpecCheck non trovato: eseguire scripts/install-opencode oppure impostare SPECCHECK_ROOT")
}

function resolvePython(repoRoot: string): string {
  const winVenv = path.join(repoRoot, ".venv", "Scripts", "python.exe")
  if (existsSync(winVenv)) return winVenv
  const unixVenv = path.join(repoRoot, ".venv", "bin", "python")
  if (existsSync(unixVenv)) return unixVenv
  return process.platform === "win32" ? "python" : "python3"
}

export default tool({
  description:
    "Verifica che i casi d'uso (Mermaid/PlantUML/XMI/Markdown) siano riportati nelle specifiche dei requisiti e restituisce la dashboard delle discrepanze SpecCheck.",
  args: {
    input: tool.schema.string().optional().describe("Sorgente UC (default: .speccheck/config.json)"),
    requirements: tool.schema.string().optional().describe("File o cartella dei requisiti (default: config)"),
    docs: tool.schema.string().optional().describe("Cartella opzionale con schede UC Markdown"),
    out: tool.schema.string().optional().describe("Percorso JSON opzionale del report"),
    html: tool.schema.string().optional().describe("Percorso opzionale del report HTML"),
    format: tool.schema.enum(["terminal", "json", "both"]).optional(),
  },
  async execute(args, context) {
    const projectDir = (context as { directory?: string } | undefined)?.directory ?? process.cwd()
    const repoRoot = resolveSpecCheckRoot(projectDir)
    const cliArgs = ["-m", "speccheck.cli", "verify-uc-req", "--format", args.format ?? "terminal", "--no-color"]
    for (const key of ["input", "requirements", "docs", "out", "html"] as const) {
      if (args[key]) cliArgs.push(`--${key}`, args[key] as string)
    }
    try {
      const { stdout, stderr } = await execFileAsync(resolvePython(repoRoot), cliArgs, {
        cwd: projectDir,
        env: { ...process.env, PYTHONPATH: path.join(repoRoot, "prototype"), PYTHONIOENCODING: "utf-8" },
        maxBuffer: 20 * 1024 * 1024,
      })
      return stderr ? `${stdout}\n[stderr]\n${stderr}` : stdout
    } catch (error) {
      const failure = error as { code?: number; stdout?: string; stderr?: string }
      if (typeof failure.code === "number") return `${failure.stdout ?? ""}\n${failure.stderr ?? ""}`
      throw error
    }
  },
})
