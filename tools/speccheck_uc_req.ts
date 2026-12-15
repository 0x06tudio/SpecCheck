import { tool } from "@opencode-ai/plugin"
import { execFile } from "node:child_process"
import { existsSync } from "node:fs"
import path from "node:path"
import { promisify } from "node:util"

const execFileAsync = promisify(execFile)

function resolveSpecCheckRoot(): string {
  const fromEnv = process.env.SPECCHECK_ROOT
  if (fromEnv && existsSync(path.join(fromEnv, "prototype", "speccheck"))) {
    return fromEnv
  }
  const cwd = process.cwd()
  if (existsSync(path.join(cwd, "prototype", "speccheck"))) {
    return cwd
  }
  return path.resolve(__dirname, "..")
}

function resolvePython(repoRoot: string): string {
  const winVenv = path.join(repoRoot, ".venv", "Scripts", "python.exe")
  if (existsSync(winVenv)) {
    return winVenv
  }
  const unixVenv = path.join(repoRoot, ".venv", "bin", "python")
  if (existsSync(unixVenv)) {
    return unixVenv
  }
  return process.platform === "win32" ? "python" : "python3"
}

export default tool({
  description:
    "Esegue il sidecar SpecCheck per importare diagrammi UC (Mermaid/XMI/Markdown), confrontarli con i requisiti e generare la dashboard delle discrepanze.",
  args: {
    input: tool.schema
      .string()
      .describe("Percorso sorgente UC (.mmd, .xmi, .md, .jsonl o cartella)"),
    requirements: tool.schema
      .string()
      .describe("Percorso del file Markdown dei requisiti"),
    docs: tool.schema
      .string()
      .optional()
      .describe("Cartella opzionale con schede UC-*.md per arricchire i diagrammi"),
    out: tool.schema
      .string()
      .optional()
      .describe("Percorso JSON opzionale per salvare il report completo"),
    format: tool.schema
      .enum(["terminal", "json", "both"])
      .optional()
      .describe("Formato output del sidecar (default: terminal)"),
  },
  async execute(args) {
    const repoRoot = resolveSpecCheckRoot()
    const prototypeDir = path.join(repoRoot, "prototype")
    const python = resolvePython(repoRoot)

    const cliArgs = [
      "-m",
      "speccheck.cli",
      "verify-uc-req",
      "--input",
      args.input,
      "--requirements",
      args.requirements,
      "--format",
      args.format ?? "terminal",
      "--no-color",
    ]
    if (args.docs) {
      cliArgs.push("--docs", args.docs)
    }
    if (args.out) {
      cliArgs.push("--out", args.out)
    }

    const { stdout, stderr } = await execFileAsync(python, cliArgs, {
      cwd: repoRoot,
      env: {
        ...process.env,
        PYTHONPATH: prototypeDir,
      },
      maxBuffer: 10 * 1024 * 1024,
    })

    return stderr ? `${stdout}\n[stderr]\n${stderr}` : stdout
  },
})
