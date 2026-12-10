import { Plugin } from "@opencode/plugin"
import { execFile } from "node:child_process"
import { existsSync } from "node:fs"
import path from "node:path"
import { promisify } from "node:util"

const execFileAsync = promisify(execFile)

type SpeccheckArgs = {
  input: string
  requirements: string
  docs?: string
  out?: string
  format?: "terminal" | "json" | "both"
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value)
}

function parseArgs(value: unknown): SpeccheckArgs {
  if (!isRecord(value)) {
    throw new Error("tool arguments must be an object")
  }
  const input = value.input
  const requirements = value.requirements
  const docs = value.docs
  const out = value.out
  const format = value.format
  if (typeof input !== "string" || typeof requirements !== "string") {
    throw new Error("input and requirements must be strings")
  }
  if (docs !== undefined && typeof docs !== "string") {
    throw new Error("docs must be a string")
  }
  if (out !== undefined && typeof out !== "string") {
    throw new Error("out must be a string")
  }
  if (
    format !== undefined &&
    format !== "terminal" &&
    format !== "json" &&
    format !== "both"
  ) {
    throw new Error("format must be terminal, json, or both")
  }
  return {
    input,
    requirements,
    docs,
    out,
    format,
  }
}

function resolveSpecCheckRoot(projectDir: string): string {
  const configuredRoot = process.env.SPECCHECK_ROOT
  if (configuredRoot) {
    if (!existsSync(path.join(configuredRoot, "prototype", "speccheck"))) {
      throw new Error(`SPECCHECK_ROOT does not point to a SpecCheck repository: ${configuredRoot}`)
    }
    return path.resolve(configuredRoot)
  }
  if (existsSync(path.join(projectDir, "prototype", "speccheck"))) {
    return projectDir
  }
  throw new Error("Set SPECCHECK_ROOT to the SpecCheck repository before running this tool")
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

export default Plugin.define({
  id: "speccheck",
  async setup(ctx) {
    await ctx.tool.transform((editor) => {
      editor.add({
        name: "speccheck_uc_req",
        description:
          "Esegue il sidecar SpecCheck per importare diagrammi UC (Mermaid/XMI/Markdown), confrontarli con i requisiti e generare la dashboard delle discrepanze.",
        options: { codemode: false },
        input: {
          type: "object",
          properties: {
            input: {
              type: "string",
              description: "Percorso sorgente UC (.mmd, .xmi, .md, .jsonl o cartella)",
            },
            requirements: {
              type: "string",
              description: "Percorso del file Markdown dei requisiti",
            },
            docs: {
              type: "string",
              description: "Cartella opzionale con schede UC-*.md per arricchire i diagrammi",
            },
            out: {
              type: "string",
              description: "Percorso JSON opzionale per salvare il report completo",
            },
            format: {
              type: "string",
              enum: ["terminal", "json", "both"],
              description: "Formato output del sidecar (default: terminal)",
            },
          },
          required: ["input", "requirements"],
          additionalProperties: false,
        },
        execute: async (value) => {
          const args = parseArgs(value)
          const repoRoot = resolveSpecCheckRoot(ctx.location.directory)
          const prototypeDir = path.join(repoRoot, "prototype")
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

          const { stdout, stderr } = await execFileAsync(resolvePython(repoRoot), cliArgs, {
            cwd: repoRoot,
            env: {
              ...process.env,
              PYTHONPATH: prototypeDir,
            },
            maxBuffer: 10 * 1024 * 1024,
          })

          return { content: stderr ? `${stdout}\n[stderr]\n${stderr}` : stdout }
        },
      })
    })
  },
})
