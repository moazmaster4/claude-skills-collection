---
name: antigravity-delegate
description: >-
  Delegate complex architectural, coding, multi-agent orchestration, or deep codebase research tasks
  to Google Antigravity (AGY) as an autonomous implementer or strategic planner. Use this whenever another
  model or orchestrator wants to run Antigravity, inspect its transcripts, send it tasks, dialogue with it,
  or have it manage full-stack implementation pipelines.
license: MIT
compatibility: Requires the `agy` CLI installed (`/root/.local/bin/agy`), Node 18+, and standard Linux tools. The orchestrator must be able to run shell commands and read files.
metadata:
  version: 1.0.0
---

# Antigravity Delegate (AGY)

You are the **orchestrator**. This skill lets you hand ambitious, complex architectural and coding tasks to **Google Antigravity (AGY)** — DeepMind's flagship advanced agentic assistant — then read its transcripts, verify its work, and land the solution.

Antigravity features native subagents, full file/shell autonomy, persistent artifact generation (with Mermaid diagrams and carousels), sandboxed execution, and structured conversational transcripts.

---

## 1. When to Use This Skill

- You want an autonomous agent that can define, launch, and coordinate **subagent hierarchies** (e.g. parallel research, code reviews, specialized tests).
- You need deep codebase analysis or multi-step execution where the agent maintains persistent artifacts and scratch scripts.
- Another model (e.g. Claude Code, OpenCode, or OmniRush) wants to delegate a high-level task to Antigravity, inspect what it did, and dialogue with it.

### When NOT to use this:
- Simple one-line edits that take fewer than 30 seconds to do inline.
- When `agy` CLI is not installed or configured.

---

## 2. Antigravity Architecture & File Locations

When Antigravity runs, it operates within a well-structured state directory:

- **App Data Directory:** `~/.gemini/antigravity-cli/`
- **Conversations & Brain Directory:** `~/.gemini/antigravity-cli/brain/<conversation-id>/`
- **Artifacts Directory:** Markdown artifacts, architecture reports, and plans are stored directly in:
  `~/.gemini/antigravity-cli/brain/<conversation-id>/*.md`
- **Scratch Directory:** Temporary test scripts, debug snippets, and logs persist in:
  `~/.gemini/antigravity-cli/brain/<conversation-id>/scratch/`
- **Background Task Logs:**
  `~/.gemini/antigravity-cli/brain/<conversation-id>/.system_generated/tasks/task-<id>.log`

---

## 3. How to Read & Inspect Antigravity Conversations

Every action Antigravity takes is recorded in real-time in a structured JSON Lines file:

- **Compact Transcript:** `~/.gemini/antigravity-cli/brain/<conversation-id>/.system_generated/logs/transcript.jsonl`
- **Full Transcript:** `~/.gemini/antigravity-cli/brain/<conversation-id>/.system_generated/logs/transcript_full.jsonl`

### Transcript Object Schema:
Each line in `transcript.jsonl` is a JSON object with:
- `step_index`: Sequence number of the step.
- `source`: `USER_EXPLICIT`, `MODEL`, or `SYSTEM`.
- `type`: `USER_INPUT` (user prompt), `PLANNER_RESPONSE` (agent reasoning/tools), etc.
- `content`: Text response or tool output.
- `thinking`: Internal reasoning / chain-of-thought of the model.
- `tool_calls`: Array of tools called (e.g. `read_file`, `write_file`, `edit_file`, `run_command`, `invoke_subagent`).

### Python Inspection Snippet:
To read the latest turns of an Antigravity conversation:
```python
import json

transcript_path = "/root/.gemini/antigravity-cli/brain/<conversation-id>/.system_generated/logs/transcript.jsonl"
with open(transcript_path, "r") as f:
    for line in f:
        step = json.loads(line)
        if step.get("type") == "USER_INPUT":
            print(f"User: {step.get('content')}")
        elif step.get("type") == "PLANNER_RESPONSE":
            print(f"AGY: {step.get('content', '')[:200]}...")
```

---

## 4. Running & Dialoguing with Antigravity via CLI

### A. One-Shot Headless Run (Print Mode)
To dispatch a task and receive the final answer on stdout:
```bash
agy -p "ضع هنا نص المهمة أو التعليمات المحددة"
```

### B. Continuing an Existing Conversation
To continue or send a follow-up message to an existing conversation ID:
```bash
agy -s <conversation-id> -p "هنا رسالة المتابعة أو تصحيح الخطأ"
```

### C. Piping a Detailed Brief from File
```bash
cat brief.md | agy -p
# Or continuing a session:
cat brief.md | agy -s <conversation-id> -p
```

### D. Model Selection
To specify the underlying Gemini model (e.g., Flash or Pro):
```bash
agy -m gemini-3.8-flash -p "المهمة المطلوبة"
```

---

## 5. The Delegation Loop

Follow these steps when delegating work to Antigravity:

1. **Formulate the Brief:**
   Define the task, files to inspect, constraints, and whether Antigravity should create an artifact report.
2. **Dispatch via Helper Relay or CLI:**
   ```bash
   node "<skill-dir>/scripts/relay.mjs" --brief brief.md --cd /path/to/repo
   ```
3. **Inspect Output & Artifacts:**
   Read `result.json` produced by the relay. If Antigravity generated an artifact (e.g. `REPORT.md`), read it directly from the brain directory.
4. **Follow-Up (Iterative Dialogue):**
   If adjustments are required, resume the session using `--session <conversation-id>` without losing prior context.
