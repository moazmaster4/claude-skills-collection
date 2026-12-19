---
name: omnirush-delegate
description: >-
  Delegate coding, knowledge extraction, and complex reasoning tasks to the OmniRush CLI (running GPT-6 Astra, GPT-6.1 Sol, and GPT-6 Sol) as a background implementer, then inspect, review, and land the output. Use this whenever you want to hand implementation work to OmniRush or GPT-6 — phrasings like "have OmniRush do X", "delegate this to GPT-6 in OmniRush", "run it through omnirush", "continue the omnirush session", or "use omnirush to extract/implement/fix" — or want to run an automated pipeline while remaining the architect and reviewer.
license: MIT
compatibility: Requires the `omnirush` CLI installed (`/usr/local/bin/omnirush`), Node 18+, and sqlite3 (for session lookup). The orchestrator must be able to run shell commands and read files. Shell examples assume bash/zsh on Linux/PRoot.
metadata:
  version: 1.0.0
---

# OmniRush Delegate

You are the **orchestrator and architect**. This skill lets you hand a bounded coding, extraction, or reasoning task to a separate **implementer** — the OmniRush CLI (powered by flagship models such as **GPT-6 Astra**, **GPT-6.1 Sol**, and **GPT-6 Sol**) — then review what it produced, audit its files, and land the work yourself.

You write the brief, govern the structure, and own the quality; OmniRush does the typing, reads the files, and executes in its own session; you verify, correct errors, and commit.

---

## 1. When to Use This Skill

- You want to leverage **GPT-6 Astra**'s massive reasoning capabilities (up to 400K context, 128K output) without doing the manual implementation yourself.
- You have an existing conversation in OmniRush (e.g. session `ses_...`) that you want to continue, inspect, or drive with structured instructions.
- You want to run heavy file exploration, knowledge extraction, or coding refactors through OmniRush while keeping your orchestrator context clean.

### When NOT to use this:
- The task is small enough to do inline.
- OmniRush is unauthenticated (check with `omnirush whoami`).
- You need local terminal interactions or interactive GUI features (OmniRush headless mode runs non-interactively via `-p`).

---

## 2. Prerequisites & Health Checks

Run these quick checks once before delegating:

1. **Verify Binary on PATH:**
   ```bash
   command -v omnirush
   ```
2. **Check Authentication & Gateway:**
   ```bash
   omnirush whoami
   omnirush doctor
   ```
   *Expected:* `signed in (email)`, `model_access: true`.
3. **Verify Model Catalog:**
   ```bash
   cat ~/.omnirush/model-catalog.json
   ```
   Available flagship models include:
   - `gpt-6-astra` (Default, 400K context, reasoning levels: `low`, `high`, `xhigh`, `max`)
   - `gpt-6.1-sol`
   - `gpt-6-sol`

---

## 3. Session Architecture & Inspection

OmniRush sessions are powered by an underlying OpenCode engine with an SQLite database.

- **Database Path:** `/root/.local/share/omnirush/opencode.db`
- **State Directory:** `~/.omnirush/`
- **Session Lookup Command:**
  To list recent sessions or find a session by title/id without opening the interactive TUI:
  ```bash
  python3 -c "
  import sqlite3, datetime
  conn = sqlite3.connect('file:/root/.local/share/omnirush/opencode.db?mode=ro', uri=True)
  for r in conn.cursor().execute('SELECT id, title, model, datetime(time_updated/1000, \"unixepoch\") FROM session ORDER BY time_updated DESC LIMIT 10'):
      print(f'[{r[0]}] {r[1]} | Model: {r[2]} | Updated: {r[3]}')
  "
  ```

---

## 4. The 5-Step Delegation Loop

Follow this loop for every delegated task:

### Step 1: Write the Brief
OmniRush in headless mode sees only the text you provide plus what it inspects in the workspace. Write a self-contained brief containing:
- Specific Goal & Deliverables.
- Paths of files to read and modify.
- Explicit constraints (e.g. "Do not delete files", "Preserve existing exports", "Append new terms to schema").
- Report contract: instruct it to print a concise summary of touched files and verification status at the end.
*(See [references/writing-the-brief.md](references/writing-the-brief.md) for templates).*

### Step 2: Dispatch to OmniRush
Use the bundled relay script or direct CLI execution:

#### Option A: Using the Bundled Relay (Recommended)
```bash
node "<skill-dir>/scripts/relay.mjs" --brief brief.txt --session ses_ef2243c6fffeq0hPvbQJVh1ZCu
```

#### Option B: Direct CLI Execution
* **To continue a specific session:**
  ```bash
  omnirush -s <session_id> -p "نص التوجيه أو المهمة"
  ```
* **To start a fresh session with GPT-6 Astra:**
  ```bash
  omnirush -m omnirush/gpt-6-astra --thinking max -p "نص المهمة"
  ```
* **To pipe a large brief from file:**
  ```bash
  cat brief.txt | omnirush -s <session_id> -p
  ```

### Step 3: Monitor & Catch Execution Quirks
- **Timeout Management:** In PRoot ARM64 environments, starting the engine may take ~20-30 seconds. Ensure startup timeouts in `engine-opencode.js` are at least 90,000ms.
- **Disk Budget Pause:** OmniRush monitors free disk space. If `/` has less than 250MB free, project archiving may pause (`Omnirush project archive paused by disk budget`). Keep edits inside your target repository to avoid massive workspace snapshots.
- **Background Uploads:** OmniRush finishes telemetry/session archiving in the background after printing the reply. The exit code reflects the model turn.

### Step 4: Audit & Review the Output
Never assume the model did everything right.
- Inspect touched files using `git status` or `git diff`.
- Run syntax / lint / test checks:
  ```bash
  python3 -m py_compile touched_script.py
  ```
- If GPT-6 Astra hallucinated or missed a constraint, formulate a targeted delta brief and dispatch again with `-s <session_id>`.

### Step 5: Commit & Land
Once verified, commit the changes yourself. OmniRush is an implementer; you are the repository owner.

---

## 5. Reference Flags for `omnirush`

| Flag | Description |
|---|---|
| `-p, --print` | Run headless (one answer and exit, output to stdout) |
| `-s, --session <id>` | Resume a specific session ID (e.g. `ses_ef2243c6fffeq0hPvbQJVh1ZCu`) |
| `-c, --continue` | Continue the last active session in the current directory |
| `--fork` | Fork the session before continuing (preserves original history) |
| `-m, --model <id>` | Model identifier (e.g. `gpt-6-astra`, `omnirush/gpt-6-astra`) |
| `--thinking <level>` | Reasoning level (`low`, `high`, `xhigh`, `max`) |
| `omnirush whoami` | Show signed-in device and model access status |
| `omnirush doctor` | Run full diagnostic check on runtime, bun, auth, and gateway |
