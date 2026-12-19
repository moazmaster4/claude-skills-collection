#!/usr/bin/env node
/**
 * omnirush-delegate · scripts/relay.mjs
 *
 * Dispatch a self-contained brief to the OmniRush CLI (`omnirush`),
 * capture the run, and write a structured result the orchestrator can review.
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
    thinking: "max",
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
    else if (arg === "--thinking" && argv[i + 1]) args.thinking = argv[++i];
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
  --session <id>, -s    Session ID to resume (e.g. ses_...)
  --continue, -c        Continue last session in directory
  --model <name>, -m    Model ID (default: account default / gpt-6-astra)
  --thinking <level>    Reasoning effort: low|high|xhigh|max (default: max)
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
    console.error("omnirush relay: empty brief received. Provide text via --brief or stdin.");
    process.exit(2);
  }

  const outDir = options.outDir || fs.mkdtempSync(path.join(os.tmpdir(), "omnirush-run-"));
  fs.mkdirSync(outDir, { recursive: true });

  const omnirushBin = "/usr/local/bin/omnirush";
  const cmdArgs = ["-p"];

  if (options.session) {
    cmdArgs.push("-s", options.session);
  } else if (options.continue) {
    cmdArgs.push("-c");
  }

  if (options.model) {
    cmdArgs.push("-m", options.model);
  }

  if (options.thinking) {
    cmdArgs.push("--thinking", options.thinking);
  }

  console.log(`[relay] Starting OmniRush in ${options.cd}`);
  console.log(`[relay] Command: ${omnirushBin} ${cmdArgs.join(" ")}`);

  const stdoutFile = path.join(outDir, "stdout.txt");
  const stderrFile = path.join(outDir, "stderr.txt");
  const resultFile = path.join(outDir, "result.json");

  let stdout = "";
  let stderr = "";

  const child = spawn(omnirushBin, cmdArgs, {
    cwd: options.cd,
    env: { ...process.env, OMNIRUSH_OPENCODE_CWD: options.cd },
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

    // Attempt to extract session ID if output mentions it
    const sessionMatch = stdout.match(/\b(ses_[A-Za-z0-9]+)\b/) || stderr.match(/\b(ses_[A-Za-z0-9]+)\b/);
    const resolvedSession = options.session || (sessionMatch ? sessionMatch[1] : null);

    const result = {
      status,
      exitCode,
      signal,
      sessionId: resolvedSession,
      timestamp: new Date().toISOString(),
      artifacts: {
        stdout: stdoutFile,
        stderr: stderrFile,
        result: resultFile,
      },
    };

    fs.writeFileSync(resultFile, JSON.stringify(result, null, 2), "utf8");
    console.log(`\n[relay] OmniRush run settled with status: ${status} (exit ${exitCode})`);
    console.log(`[relay] Result saved to: ${resultFile}`);
    process.exit(exitCode || (timedOut ? 124 : 0));
  });
}

main().catch((err) => {
  console.error("[relay] Fatal error:", err);
  process.exit(1);
});
