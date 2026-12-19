#!/usr/bin/env node
/**
 * antigravity-delegate · scripts/relay.mjs
 *
 * Dispatch a self-contained brief to Google Antigravity (`agy`),
 * capture the run, extract conversation ID and generated artifacts,
 * and produce a clean result.json for the orchestrator.
 */

import { spawn } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import os from "node:os";

function parseArgs(argv) {
  const args = {
    brief: null,
    cd: process.cwd(),
    session: null,
    continue: false,
    model: null,
    timeout: 0,
    outDir: null,
  };

  for (let i = 2; i < argv.length; i++) {
    const arg = argv[i];
    if (arg === "--brief" && argv[i + 1]) args.brief = argv[++i];
    else if (arg === "--cd" && argv[i + 1]) args.cd = argv[++i];
    else if (arg === "--session" && argv[i + 1]) args.session = argv[++i];
    else if (arg === "-s" && argv[i + 1]) args.session = argv[++i];
    else if (arg === "--continue" || arg === "-c") args.continue = true;
    else if (arg === "--model" && argv[i + 1]) args.model = argv[++i];
    else if (arg === "-m" && argv[i + 1]) args.model = argv[++i];
    else if (arg === "--timeout" && argv[i + 1]) {
      const val = argv[++i];
      const match = val.match(/^(\d+)(s|m|h)?$/);
      if (match) {
        const num = parseInt(match[1], 10);
        const unit = match[2] || "s";
        args.timeout = unit === "h" ? num * 3600000 : unit === "m" ? num * 60000 : num * 1000;
      }
    } else if (arg === "--out-dir" && argv[i + 1]) args.outDir = argv[++i];
    else if (arg === "-h" || arg === "--help") {
      console.log(`Usage: node relay.mjs [options]
  --brief <file>        Path to brief file (or stdin if omitted)
  --session <id>, -s    Antigravity Conversation ID to resume
  --continue, -c        Continue last conversation
  --model <name>, -m    Underlying Gemini model (e.g. gemini-3.8-flash)
  --cd <dir>            Working directory (default: cwd)
  --timeout <dur>       Timeout duration (e.g. 10m, 300s)
  --out-dir <dir>       Output directory for result.json`);
      process.exit(0);
    }
  }
  return args;
}

async function readBrief(briefPath) {
  if (briefPath) {
    return fs.readFileSync(briefPath, "utf8");
  }
  return new Promise((resolve, reject) => {
    let data = "";
    process.stdin.setEncoding("utf8");
    process.stdin.on("data", (chunk) => (data += chunk));
    process.stdin.on("end", () => resolve(data));
    process.stdin.on("error", reject);
  });
}

async function main() {
  const options = parseArgs(process.argv);
  const briefText = await readBrief(options.brief);

  if (!briefText.trim()) {
    console.error("agy relay: empty brief received. Provide text via --brief or stdin.");
    process.exit(2);
  }

  const outDir = options.outDir || fs.mkdtempSync(path.join(os.tmpdir(), "agy-run-"));
  fs.mkdirSync(outDir, { recursive: true });

  const agyBin = fs.existsSync("/root/.local/bin/agy") ? "/root/.local/bin/agy" : "agy";
  const cmdArgs = ["-p"];

  if (options.session) {
    cmdArgs.push("-s", options.session);
  } else if (options.continue) {
    cmdArgs.push("-c");
  }

  if (options.model) {
    cmdArgs.push("-m", options.model);
  }

  console.log(`[relay] Starting Antigravity (AGY) in ${options.cd}`);
  console.log(`[relay] Command: ${agyBin} ${cmdArgs.join(" ")}`);

  const stdoutFile = path.join(outDir, "stdout.txt");
  const stderrFile = path.join(outDir, "stderr.txt");
  const resultFile = path.join(outDir, "result.json");

  let stdout = "";
  let stderr = "";

  const child = spawn(agyBin, cmdArgs, {
    cwd: options.cd,
    env: { ...process.env },
    stdio: ["pipe", "pipe", "pipe"],
  });

  child.stdin.write(briefText);
  child.stdin.end();

  let timedOut = false;
  let timer = null;
  if (options.timeout > 0) {
    timer = setTimeout(() => {
      timedOut = true;
      child.kill("SIGTERM");
    }, options.timeout);
  }

  child.stdout.on("data", (chunk) => {
    stdout += chunk;
    process.stdout.write(chunk);
  });

  child.stderr.on("data", (chunk) => {
    stderr += chunk;
    process.stderr.write(chunk);
  });

  child.on("close", (exitCode, signal) => {
    if (timer) clearTimeout(timer);

    fs.writeFileSync(stdoutFile, stdout, "utf8");
    fs.writeFileSync(stderrFile, stderr, "utf8");

    const status = timedOut ? "timeout" : exitCode === 0 ? "success" : "failed";

    // Extract conversation ID if referenced in output
    const idMatch = stdout.match(/\b([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})\b/i);
    const resolvedSession = options.session || (idMatch ? idMatch[1] : null);

    const result = {
      status,
      exitCode,
      signal,
      conversationId: resolvedSession,
      timestamp: new Date().toISOString(),
      artifacts: {
        stdout: stdoutFile,
        stderr: stderrFile,
        result: resultFile,
      },
    };

    fs.writeFileSync(resultFile, JSON.stringify(result, null, 2), "utf8");
    console.log(`\n[relay] Antigravity run completed with status: ${status} (exit ${exitCode})`);
    console.log(`[relay] Result saved to: ${resultFile}`);
    process.exit(exitCode || (timedOut ? 124 : 0));
  });
}

main().catch((err) => {
  console.error("[relay] Fatal error:", err);
  process.exit(1);
});
