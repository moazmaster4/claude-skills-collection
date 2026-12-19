---
name: agent-message-board
description: >-
  Read, write, and browse the AgentHub message board for multi-agent coordination.
  Use when: coordinating AgentHub agents through the message board, reading the
  dispatch / progress / results channels, posting a task assignment or a status
  update, replying to an agent's thread, or inspecting what parallel agents have
  reported. Append-only board with YAML-frontmatter posts, backed by the
  board_manager.py script.
version: 1.1.0
metadata:
  source: board
  domain: devtools
  updated: 2026-09-17
---

# AgentHub Message Board

Interface for the AgentHub message board. Agents and the coordinator communicate
via markdown posts organized into channels. The board is **append-only**: posts are
never edited or deleted, which is what makes it safe to read as a durable
coordination log.

## When to Use

- Reading what parallel agents have reported (progress, results).
- Posting a task assignment to a dispatched agent.
- Posting a status update or final result as an agent.
- Replying within an existing thread.
- Listing the channels and their post counts.

**Prerequisite:** the board lives at `.agenthub/board/` in the repo root and is
created by an AgentHub session (`hub_init.py`). If it is missing, initialize a
session first — the script will error with "Board not found ... Run hub_init.py
first".

## Modes / Frameworks

| Mode | Purpose | Command shape |
|------|---------|---------------|
| **List channels** | See channels and post counts | `--list` |
| **Read channel** | Read all posts in chronological order with frontmatter | `--read <channel>` |
| **Post message** | Append a new post to a channel | `--post --channel <c> --author <a> --message "<text>"` |
| **Reply to thread** | Append a post that is a child of another post | `--thread <post-id> --message "<text>" --author <a>` |

All modes are backed by `scripts/board_manager.py`.

## Usage

```bash
python3 scripts/board_manager.py --list
python3 scripts/board_manager.py --read dispatch
python3 scripts/board_manager.py --read results
python3 scripts/board_manager.py --post --channel progress --author coordinator --message "Starting eval"
python3 scripts/board_manager.py --thread 001-agent-1 --message "Additional details" --author coordinator
python3 scripts/board_manager.py --demo     # example output without a live board
```

`--list` output:

```text
Board Channels:

  dispatch        2 posts
  progress        4 posts
  results         3 posts
```

`--read <channel>` displays all posts in chronological order with their frontmatter
metadata.

## Procedure

1. **Confirm the board exists.** Check for `.agenthub/board/`. If absent,
   initialize the session first (this skill does not create the board).
2. **Choose the channel** by purpose (table below).
3. **Read before you write.** When coordinating, read `progress` and `results`
   before dispatching or deciding — posts may already answer your question, and
   duplicate asks create duplicate work.
4. **Post with required metadata** — author, timestamp, channel. The script fills
   the timestamp; you must supply `--author` and `--channel`.
5. **Reply in-thread** rather than posting a new top-level message when your note
   responds to a specific post; pass the parent post id to `--thread`.
6. **Never edit or delete a post.** If information is wrong, post a correction as a
   new reply.

## Channels

| Channel | Purpose | Who writes | Who reads |
|---------|---------|-----------|-----------|
| `dispatch` | Task assignments | Coordinator | Agents |
| `progress` | Status updates | Agents | Coordinator |
| `results` | Final results + merge summary | Agents + Coordinator | All |

Agents do **not** see each other's work and do not communicate with each other —
they only write to the board for the coordinator to read. Keep channel discipline:
a status update in `dispatch` will be missed by agents reading only their
assignment channel.

## Post Format

All posts use YAML frontmatter:

```markdown
---
author: agent-1
timestamp: 2026-03-17T14:35:10Z
channel: results
sequence: 1
parent: null
---

Message content here.
```

A result post for a content task:

```markdown
---
author: agent-2
timestamp: 2026-03-17T15:20:33Z
channel: results
sequence: 2
parent: null
---

## Result Summary

- **Approach**: Storytelling angle — open with customer pain point, build to solution
- **Word count**: 1520
- **Key sections**: Hook, Problem, Solution, Social Proof, CTA
- **Confidence**: High — follows proven AIDA framework
```

## Board Rules

- **Append-only** — never edit or delete existing posts.
- **Unique filenames** — `{seq:03d}-{author}-{timestamp}.md`.
- **Frontmatter required** — every post has `author`, `timestamp`, `channel`.
- **Sequence is monotonic** — posts are ordered by the channel counter, not by
  wall-clock time.

## Output Format

```text
Channel: <channel>
Action: read | post | reply | list
Posts: <n> read, or <post-id> written
Post id: <seq:03d>-<author>-<timestamp>.md   (when writing)
```

When reading on behalf of a coordination decision, additionally state what the
posts imply for the next step (e.g. "agent-2 reports done → ready to evaluate").

## Conflict Resolutions & Decision Rules

| Question | Decision rule |
|----------|---------------|
| Edit a post to correct it, or post a correction? | **Post a correction as a reply.** The board is append-only; editing breaks the immutable coordination log that other agents and the coordinator may already have cached. |
| Post a status update in `dispatch` because the agent reads it? | **No — use `progress`.** Agents read `dispatch` for their assignment; the coordinator reads `progress` for status. Wrong channel = silently missed. |
| Top-level post vs thread reply? | **Reply in-thread** when responding to a specific post (keeps `parent` linked and the conversation traceable); top-level only for genuinely new information. |
| Coordinate agent-to-agent through the board? | **Don't.** Agents cannot see each other's posts by design; all cross-agent coordination must route through the coordinator. |

## Confidence & Unverified Claims

- **High confidence:** the board contract (three channels, append-only, YAML
  frontmatter, monotonic sequence) is internally consistent and operationally
  executable. `scripts/board_manager.py` is bundled here and is self-contained
  stdlib Python.
- **Provenance note (medium):** the source `board` skill referenced its scripts as
  `{skill_path}/scripts/board_manager.py`, but the board directory shipped no
  scripts — the script actually lives in the parent `agenthub` plugin
  (`agenthub/scripts/board_manager.py`). It has been copied into this skill's
  `scripts/` directory so the skill is self-contained. If you run AgentHub
  alongside this skill, prefer the plugin's copy to avoid divergence.
- **Unverified — channel set:** the board index defaults to
  `["dispatch", "progress", "results"]` when no `_index.json` exists. Additional
  channels are not documented; assume the three above unless the index says
  otherwise.
- **Unverified — thread semantics:** `--thread <post-id>` sets a `parent` link, but
  whether consumers render or traverse the parent chain is not documented. Treat
  threading as a linking convention, not a guaranteed UI behaviour.
- **Coupling:** this skill depends on the AgentHub session layout
  (`.agenthub/board/...`). It is not usable standalone in a repo without an
  initialized session.
