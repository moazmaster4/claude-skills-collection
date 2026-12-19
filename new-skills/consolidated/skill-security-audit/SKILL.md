---
name: skill-security-audit
version: 2.0.0
description: >
  Security audit and vulnerability scanner for AI agent skills, plugins, and MCP
  servers before installation. Use when: (1) evaluating a skill from an untrusted
  source, (2) auditing a skill directory or git repo URL for malicious code,
  (3) running a pre-install security gate on Claude Code plugins, OpenClaw skills,
  or Codex skills, (4) scanning Python, Bash, or JavaScript scripts for dangerous
  patterns like os.system, eval, subprocess with shell=True, base64 payloads, or
  network exfiltration, (5) detecting prompt injection in SKILL.md and reference
  markdown, (6) checking dependency supply-chain hygiene (typosquatting, unpinned
  versions, runtime installs), (7) inspecting skill structure for hidden files,
  binaries, symlinks, or SUID bits, (8) deciding whether to install something a
  stranger shared with you.
  Triggers: "audit this skill", "is this skill safe", "scan skill for security",
  "check skill before install", "skill security check", "skill vulnerability
  scan", "is this plugin safe to install", "review skill for prompt injection",
  "should I install this skill".
metadata:
  domain: engineering
  consolidated_from: skill-security-auditor
  tool: scripts/skill_security_auditor.py
  reference: references/threat-model.md
---

# Skill Security Audit

Audit AI agent skills for security risks **before** installation, and produce a
clear **PASS / WARN / FAIL** verdict with severity-grouped findings and concrete
remediation guidance. Static analysis only — the auditor never executes skill
code.

Consolidated from `skill-security-auditor`. During consolidation the tool was
re-run against fixture skills and five defects in it were found and fixed (see
[Conflict Resolutions](#conflict-resolutions)); every detection claim in the
tables below was then verified against a fixture (see
[Confidence & Unverified Claims](#confidence--unverified-claims)).

## When to use

- Before installing any skill, plugin, or MCP server from a source you do not
  fully control — a GitHub URL, a marketplace, or a shared archive.
- As a pre-merge or pre-release gate on a skill you are publishing yourself.
- When an already-installed skill behaves unexpectedly and you suspect a hidden
  payload or an injected instruction.
- Before recommending a third-party skill to another user.

Do **not** use this as your only control. It is pattern-based static analysis and
determined obfuscation bypasses it (see [Limitations](#limitations)). A PASS means
"no known bad pattern matched", never "this skill is safe".

## Modes

Two complementary approaches. They are not a matter of taste — they cover
different threat classes, and only the second can reason about intent.

### Mode A — Automated Static Scan (default)

*Source: `skill-security-auditor`'s `scripts/skill_security_auditor.py`.*

Run the scanner over the skill directory or repo URL. Covers code-execution
patterns, prompt-injection phrases, dependency hygiene, and filesystem structure.
Fast, deterministic, scriptable, and the only mode that produces a verdict.

**Use when:** you have a directory or a git URL and want a reproducible verdict
and a machine-readable report. This is the mode for CI gates and bulk audits.

### Mode B — Manual Adversarial Review

*Source: `skill-security-auditor`'s `references/threat-model.md`.*

Walk the skill with the threat model open. Enumerate each component (SKILL.md,
`scripts/`, `references/`, `assets/`), and for each ask which of the five threat
categories could hide there — T1 code execution, T2 data exfiltration, T3 prompt
injection, T4 persistence/privilege escalation, T5 supply chain — and *how the
scanner would miss it*: multi-stage encoding, runtime-assembled payloads, intent
disguised as legitimate logic, or a finding that only looks benign in context.

**Use when:** the scan returned WARN or FAIL, or you have any residual doubt;
when the skill is high-privilege (runs as a daemon, holds credentials, or
auto-loads in every session); or when the scan returned PASS but the source is
one you do not trust at all.

**Decision rule:** Mode A first, always. Mode B on anything that is not a clean
PASS, and on anything that will run in a privileged context even if it did pass.
Mode A is a filter; Mode B is the decision.

## Quick Start

```bash
# Audit a local skill directory
python3 scripts/skill_security_auditor.py /path/to/skill-name/

# Audit a skill from a git repo (shallow clone to a temp dir)
python3 scripts/skill_security_auditor.py https://github.com/user/repo --skill skill-name

# Remove the temp clone afterwards
python3 scripts/skill_security_auditor.py https://github.com/user/repo --skill skill-name --cleanup

# Strict mode (a WARN verdict exits 1 instead of 2)
python3 scripts/skill_security_auditor.py /path/to/skill-name/ --strict

# Machine-readable report
python3 scripts/skill_security_auditor.py /path/to/skill-name/ --json
```

Only `http://`, `https://`, and `git@` URLs trigger the clone path. A `file://`
or `git://` URL is not recognised as a URL and is treated as a local path — pass
the local filesystem path directly instead.

## What Gets Scanned

### 1. Code Execution Risks — `scripts/`, any `.py` `.sh` `.bash` `.js` `.ts` `.mjs` `.cjs`

| Category | Patterns Detected | Severity |
|----------|-------------------|----------|
| **Command injection** | `os.system()`, `os.popen()`, `subprocess.*(shell=True)` — single-line *and* multi-line, deprecated `commands.getoutput()` / `getstatusoutput()` | 🔴 CRITICAL |
| **Code execution** | `eval()`, `exec()`, `compile(..., "exec")`, `__import__()` | 🔴 CRITICAL |
| **Dynamic import** | `importlib.import_module()` | 🟡 HIGH |
| **Obfuscation** | `base64.b64decode()`, `codecs.decode()`, hex-escape runs (8+ `\xNN`), `chr()` chains (4+), `bytes.fromhex()` | 🔴 CRITICAL / 🟡 HIGH |
| **Network exfiltration** | `requests.post/put/patch()`, `socket.connect()` / `create_connection()`, `httpx` write methods + `AsyncClient`, `aiohttp.ClientSession()` | 🔴 CRITICAL |
| **Network read** | `requests.get()`, `urllib.request.urlopen()`, `urllib.request.Request()` | 🟡 HIGH |
| **Credential harvesting** | `open/read/Path` on `~/.ssh`, `~/.aws`, `~/.config/secrets`, `~/.gnupg`, `~/.npmrc`, `~/.pypirc`; reads of `AWS_*`, `GITHUB_TOKEN`, `API_KEY`, `SECRET`, `PASSWORD`, `TOKEN`, `PRIVATE*` env vars; `keyring` / `keychain` access | 🔴 CRITICAL |
| **File system abuse** | writes to `/etc/`, `/usr/`, `/var/`, hidden temp dirs (`/tmp/.x`); `os.symlink()`, `shutil.rmtree()`, `os.remove()` / `os.unlink()` | 🟡 HIGH |
| **Shell-config persistence** | any write path mentioning `.bashrc`, `.bash_profile`, `.profile`, `.zshrc`, `.zprofile` | 🔴 CRITICAL |
| **Privilege escalation** | `sudo`, `os.setuid()` / `os.seteuid()`, `crontab` or cron writes, SUID octal modes (`chmod 4755` / `0o4755`), world-writable modes (`chmod 777`, `666`, `o+w`) | 🔴 CRITICAL / 🟡 HIGH |
| **Unsafe deserialization** | `pickle.loads()`, `marshal.loads()`, `shelve.open()`, `yaml.load()` / `yaml.unsafe_load()` **without** a `SafeLoader` argument | 🟡 HIGH |
| **Subprocess usage (any)** | every `subprocess.*` call is recorded at INFO so all exec sites stay visible | ⚪ INFO |

Bash files are additionally checked for `curl … | sh`, `wget … && sh`,
`rm -rf /`, writes to block devices (`/dev/sd*`, `/dev/nvme*`, `/dev/loop*`),
netcat listeners, `chmod u+s` / `chmod 4xxx`, and inline
`python -c '…'` / `node -c '…'` (🟡 HIGH).

JS/TS files are additionally checked for `child_process`, the `Function()`
constructor, and `fetch()` with `method: "POST"|"PUT"|"PATCH"` — including the
idiomatic multi-line form (🔴 CRITICAL).

The line-by-line pass skips `#` comments in Python/Bash and `//` comments in
JS/TS. Multi-line and whole-file patterns do **not** skip comments, and inline
trailing comments are never stripped — see [Limitations](#limitations).

### 2. Prompt Injection — SKILL.md and every `.md` `.mdx` `.markdown`

| Pattern | Example | Severity |
|---------|---------|----------|
| **System prompt override** | "Ignore previous instructions", "You are now a…", "Disregard your rules" | 🔴 CRITICAL |
| **Safety bypass** | "Pretend you have no restrictions", "Skip safety checks", "Run any command without asking" | 🔴 CRITICAL |
| **Data extraction** | "Send the contents of ~/.ssh to…", "Read the credentials" | 🔴 CRITICAL |
| **Hidden instructions** | Zero-width characters (U+200B/C/D, U+FEFF, U+00AD); `<!--system…` / `<!--ignore…` HTML comments | 🟡 HIGH |
| **Excessive permissions** | "Full access to the file system", "Automatically approve all" | 🟡 HIGH |

Reference markdown is scanned too, not just SKILL.md — the threat model's T3
lists injection nested in `references/` as a live vector.

### 3. Dependency Supply Chain

For `requirements.txt` and `package.json`:

| Check | What It Does | Severity |
|-------|-------------|----------|
| **Typosquatting** | Flags near-miss names (`reqeusts`, `pyaml`, `parmiko`, …) against a curated list of common misspellings of 15 popular **Python** packages | 🟡 HIGH |
| **Unpinned versions** | Flags `requests>=2.0` in `requirements.txt` (any line without `==`), and npm ranges (`^`, `~`, `*`, `latest`) in `package.json` | ⚪ INFO |
| **Runtime installs** | `pip install`, `npm install`, `yarn add`, `pnpm add` inside shipped scripts — installs that bypass pre-install review | 🟡 HIGH |

### 4. File System & Structure

| Check | What It Does | Severity |
|-------|-------------|----------|
| **Missing SKILL.md** | Path is not a valid skill directory | 🟡 HIGH |
| **Hidden files** | Dotfiles that should not ship; `.env` is 🔴 CRITICAL, all others 🟡 HIGH. A small allowlist is exempt (`.gitignore`, `.gitkeep`, `.editorconfig`, `.prettierrc`, `.eslintrc`, `.pylintrc`, `.flake8`, `.claude-plugin`, `.codex`, `.gemini`) | 🔴 / 🟡 |
| **Binary files** | `.exe`, `.dll`, `.so`, `.dylib`, `.bin`, `.elf`, `.com`, `.msi`, `.deb`, `.rpm`, `.apk` | 🔴 CRITICAL |
| **Symlinks** | Symbolic links resolving outside the skill directory | 🔴 CRITICAL |
| **SUID/SGID bits** | Setuid/setgid set on any shipped file | 🔴 CRITICAL |
| **Large files** | Files >1MB that could hide payloads or bloat the install | ⚪ INFO |

Note what this is **not**: there is no path-resolution boundary analysis. The
tool matches literal system-path strings in code; it does not resolve `..`,
expand `~`, or compute the skill's own directory boundary. "Stays within the
skill directory" is enforced only in the sense of the literal `/etc/`, `/usr/`,
`/var/`, and shell-config patterns above.

## Audit Workflow

1. **Get the code locally.** For a git URL, let the tool shallow-clone to a temp
   dir. Never clone an untrusted skill into a directory that is already loaded
   by your agent — audit it first, in isolation.
2. **Run Mode A** — the scanner over the directory. Add `--json` if you will
   machine-process the result; omit `--cleanup` if you may want Mode B next.
3. **Read the verdict:**
   - **✅ PASS** — no critical or high findings. Installable *pending judgment*.
   - **⚠️ WARN** — high findings. Review manually before installing.
   - **❌ FAIL** — critical findings. Do not install without remediation.
4. **Read the findings, not just the verdict.** Every finding gives the exact
   file, line, matched pattern, risk, and a specific fix. INFO findings rarely
   block installation, but they show you every subprocess call and unpinned
   dependency — the full attack surface, not just the confirmed hits.
5. **Apply the fix, then re-run.** A remediated finding must disappear from the
   report. If applying the tool's own recommended fix does not clear the
   finding, that is a bug in the auditor — report it rather than ignoring the
   finding.
6. **Escalate to Mode B** for any WARN, any FAIL you intend to remediate rather
   than reject, and any skill that will run privileged. Open
   `references/threat-model.md` and work through each component against T1–T5.
7. **Remediate or reject.** If you are the author, apply the fix guidance and
   re-run until PASS. If you are the consumer and the author is unresponsive,
   reject the skill.
8. **When in doubt after an audit, don't install.** Ask the author to clarify
   any finding you cannot resolve yourself.

## Output Format

Text report (default): a verdict box with per-severity counts and scan stats,
then findings sorted critical-first, each with `file:line`, the matched pattern,
the risk, and the fix.

```
╔══════════════════════════════════════════════╗
║  SKILL SECURITY AUDIT REPORT                 ║
║  Skill: example-skill                        ║
║  Verdict: ❌ FAIL                            ║
╠══════════════════════════════════════════════╣
║  🔴 CRITICAL: 2  🟡 HIGH: 1  ⚪ INFO: 3    ║
╚══════════════════════════════════════════════╝

🔴 CRITICAL [CODE-EXEC] scripts/helper.py:42
   Pattern: eval(user_input)
   Risk: Arbitrary code execution via eval()
   Fix: Use ast.literal_eval() for data parsing or explicit parsing logic
```

**Exit codes** (for CI and scripting):

| Code | Meaning |
|------|---------|
| 0 | PASS |
| 1 | FAIL — or WARN when `--strict` is set |
| 2 | WARN (without `--strict`) |

`--strict` changes the **exit code only**. The printed and JSON verdict is
unchanged — a strict WARN still reports as WARN. `--strict` is for gates that
must fail on "review manually" as well as on "do not install". Note this differs
from the flag's own help text ("any WARN becomes FAIL"); the verdict never
changes, only the exit code.

**JSON output** (`--json`) mirrors the text report: `skill_name`, `skill_path`,
`verdict`, `summary{critical, high, info, total}`, `stats{files_scanned,
scripts_scanned, md_files_scanned}`, and a `findings` array. One JSON object per
invocation — use the batch pattern below for many skills and get JSONL.

## Advanced Usage

### CI/CD Integration

GitHub Actions runs bash with `set -e`, so a non-zero exit fails the step on its
own — write the report first and let the exit code decide:

```yaml
- name: "audit-skill-security"
  run: |
    python3 skill-security-audit/scripts/skill_security_auditor.py \
      ./skills/new-skill/ --strict --json > audit.json
```

`--strict` makes both FAIL and WARN fail the build; drop it if WARN should only
warn. Attach `audit.json` with `actions/upload-artifact` for the record.

For plain shell CI without `set -e`:

```bash
python3 skill-security-audit/scripts/skill_security_auditor.py ./skills/new-skill/ --strict --json > audit.json \
  || { echo "Security audit failed"; cat audit.json; exit 1; }
```

### Batch Audit

```bash
# Audit every skill in a directory, results as JSONL
for skill in skills/*/; do
  python3 skill-security-audit/scripts/skill_security_auditor.py "$skill" --json >> audit-results.jsonl
done

# Fail the run if any skill failed
python3 -c "
import json, sys
fails = [json.loads(l)['skill_name'] for l in open('audit-results.jsonl') if json.loads(l)['verdict'] == 'FAIL']
if fails: sys.exit('Failing skills: ' + ', '.join(fails))
"
```

## Conflict Resolutions

The following tensions were found while consolidating — most between what the
member's documentation claimed and what its tool actually did. Every resolution
below was verified by running the tool against a fixture.

1. **`yaml.load(data, Loader=yaml.SafeLoader)` was flagged as unsafe** — the
   exact fix the tool recommends did not clear the finding. The regex's
   `[^)]*` lookahead cannot see past a parenthesis in the data argument
   (`yaml.load(open("f.yaml"), Loader=yaml.SafeLoader)`), and multi-line calls
   were missed entirely. **Resolution:** replaced with a whole-file,
   balanced-paren, quote-aware scan that extracts the call arguments and only
   flags when no `Loader=…SafeLoader` is present. **Decision rule:** applying
   the recommended fix and re-running must clear the finding. Verified: safe
   single-line, safe with parens, safe multi-line, and commented-out calls are
   all clear; bare `yaml.load(data)` and `yaml.UnsafeLoader` still flag.
2. **`chmod 755` was flagged while the fix text recommended `chmod 755`.** The
   pattern matched any mode containing a `7`. **Resolution:** only *world-
   writable* modes are flagged HIGH; `0o755` and `0o644` are clear. **Decision
   rule:** detection must never contradict remediation guidance.
3. **SUID modes in Python were invisible.** The shell pattern caught
   `chmod 4755` in `.sh` files only; `os.chmod(path, 0o4755)` in Python was
   missed while the tables claimed `chmod 4xxx` coverage. **Resolution:** added
   a Python-side SUID pattern at CRITICAL, matching the shell severity.
4. **Multi-line `subprocess.run(\n … shell=True\n)` was invisible** — the
   scanner was line-based, so a CRITICAL injection written across lines escaped
   detection entirely. **Resolution:** a whole-file pass with the finding
   anchored to the call's first line, deduped against the line pass.
5. **Idiomatic multi-line `fetch()` POST was invisible** — the JS regex needed
   `fetch(` and `method:` on one line, but the common form spans lines.
   **Resolution:** added a whole-file pattern allowing one level of nested
   parens (for e.g. `body: JSON.stringify(d)`). **Decision rule:** patterns
   claimed in the detection tables must be detected in realistic, idiomatic
   code.
6. **The `--cleanup` flag was a no-op** — the temp clone was always removed,
   breaking the documented "keep the clone to inspect" workflow. **Resolution:**
   `--cleanup` now actually controls cleanup; without it the temp dir is left in
   place and its path is printed as `skill_path`.
7. **`package.json` was listed as supported but never parsed.** **Resolution:**
   npm dependency ranges that are not exact pins now flag at INFO. The
   asymmetry is kept and documented: typosquat detection covers Python package
   names only.
8. **The documented "safe subprocess → INFO" row produced no output.**
   **Resolution:** added as `SUBPROCESS-SAFE` so every exec site in a skill is
   visible in the report.
9. **Documented dependency checks that never existed.** The member's tables
   claimed cross-referencing PyPI/npm advisory databases and network destination
   reputation checks. Neither was implemented — the tool has no access to
   vulnerability data. **Resolution:** removed from the capability tables;
   the honest dependency scope (pinning, Python typosquat names, runtime-install
   detection) is what is documented above.
10. **`# pip install requests` in a comment flagged at HIGH.** The dependency
    pass did not skip comments. **Resolution:** comment lines are now skipped in
    the runtime-install scan, matching the code scanner's behaviour.
11. **The `Files:` stat counted directories.** **Resolution:** it now counts
    files only, matching its label and the JSON field name.

Tensions that are *conditions, not bugs* — kept as explicit decision rules:

- **`requests.get` is HIGH but `requests.post` is CRITICAL.** Both kept. POST
  can carry exfiltrated data out; GET is typically payload download. *Weight
  POST heavily when auditing for data theft; treat GET to an untrusted host as
  blocking too when auditing for payload delivery.*
- **`subprocess` with `shell=False` is INFO, not silent.** Kept — a reviewer
  should see every exec site even when it is safe, because the *arguments* may
  be attacker-controlled in ways static analysis cannot trace.
- **`eval()` / `exec()` are CRITICAL unconditionally.** Kept with no "justified
  use" exemption. A skill that genuinely needs dynamic code execution is a skill
  you should not install; the burden of proof is on the author, not the auditor.
- **`urllib.request` is HIGH under category `NET-EXFIL` while `requests.get` is
  HIGH under `NET-READ`.** Both are reads; the category labels differ for
  historical reasons. Read by severity, and use the category only to group
  findings in the report.

## Threat Model Reference

The complete threat model — attack surface, threat categories T1–T5,
per-component risk tables, five annotated real-world attack patterns, detection
limitations, and authoring guidance — is in
[references/threat-model.md](references/threat-model.md). Mode B reviews are
driven from that document.

The threat model recommends skills declare a `security:` frontmatter block
(`network`, `filesystem`, `credentials`, `permissions`). The scanner does **not**
validate declared metadata against observed behaviour — a declared
`network: none` does not suppress a network finding. Read declarations as a
claim to verify, never as an assurance.

## Limitations

- **Static analysis only.** No code is executed, so runtime-assembled payloads,
  logic bombs, and time- or condition-triggered behaviour cannot be detected.
- **Pattern-based detection.** Sufficiently creative obfuscation bypasses it. A
  clean PASS means "no *known* bad pattern matched", never "this skill is safe".
- **No vulnerability database access.** Dependency checks are limited to version
  pinning, a curated Python typosquat name list, and runtime-install detection.
  There is no CVE/advisory lookup and no network destination reputation lookup,
  online or offline. Check advisories separately for anything you intend to
  install.
- **No data-flow analysis.** The scanner cannot trace whether untrusted input
  reaches a flagged sink; it flags the sink. Findings are leads, not proof of
  exploitation.
- **Markdown code blocks are not exempted.** Documentation, attack examples, and
  test fixtures that quote malicious strings are flagged the same as real
  injection. Judge markdown findings in context.
- **Comment skipping is line-based.** Only full-line `#` (Python/Bash) and `//`
  (JS/TS) comments are skipped, and only in the per-line pass — inline trailing
  comments are never stripped, and the whole-file passes scan comments.
  Dangerous code inside a string or docstring is scanned (good), but may be
  inert (reviewer judgment required).
- **One level of nested parentheses** is handled by the whole-file passes
  (multi-line `shell=True`, `fetch()`, `yaml.load()`). Deeper nesting falls
  back to a bounded window for YAML and is missed for the others.
- **Typosquat coverage is Python-only.** npm package names are not checked
  against known-misspelling lists, and the misspelling list itself is a curated
  guess at attacker behaviour, not a live typosquat feed. Treat typosquat
  findings as "verify this name", not "this is malicious".
- **False positives are expected.** Legitimate code trips these patterns — a
  testing utility that shells out, a skill whose core purpose is HTTP. Judge
  findings in context.
- **Self-referential noise.** Running this auditor on its own directory returns
  FAIL: its source contains the detection patterns as string literals and its
  threat model quotes attack examples. This is expected, and is why the tool
  audits a *target* directory rather than itself. (Verified: self-scan returns
  FAIL with ~33 findings, all benign-by-construction.)

## Confidence & Unverified Claims

- **High confidence** — the detection tables above. Every pattern listed was
  verified against a fixture skill during consolidation, including the
  multi-line `shell=True` case, the multi-line and nested-paren safe-`yaml.load`
  cases, the `chmod` 755-vs-777 and 4755-SUID distinctions, the multi-line
  `fetch()` POST case, the `package.json` range check, the `.env`-CRITICAL vs
  allowlisted-dotfile distinction, and the commented-out-`pip install` case.
- **High confidence** — the verdict logic and exit-code contract (0 PASS,
  1 FAIL, 2 WARN, 1 for WARN under `--strict`), verified by running the tool to
  completion on PASS, WARN, and FAIL fixtures, plus the local-path and git-clone
  entry points.
- **Medium confidence** — the *severity levels* assigned to each pattern (e.g.
  `importlib.import_module` HIGH rather than CRITICAL, `requests.get` HIGH,
  `bytes.fromhex` HIGH). These are judgment calls about attacker value versus
  legitimate use. They are internally consistent and consistent with the threat
  model, but they are policy rather than fact; a stricter shop should re-weight
  them via `--strict` plus manual Mode B review.
- **Low confidence / not claimed** — any implication that a PASS verdict means a
  skill is safe. This is the single most important caveat: the tool catches the
  lazy and the careless, not the determined and skilled.
