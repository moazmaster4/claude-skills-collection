---
name: red-team-engagement
description: "Use when planning or executing an AUTHORIZED red team engagement, adversary simulation, attack path analysis, kill-chain planning, MITRE ATT&CK technique selection, choke point identification, crown jewel targeting, or OPSEC risk assessment. Builds scored, kill-chain-ordered engagement plans from technique selection, access level, and crown jewel targets. Not for vulnerability scanning or incident response."
version: 2.0.0
metadata:
  family: red-team-engagement
  domain: engineering
  members_consolidated:
    - red-team
  source_skill_version: 1.0.0
  requires_authorization: true
---

# Red Team Engagement

Red team engagement planning and attack path analysis for **authorized** offensive security simulations. This is structured adversary simulation to test detection, response, and control effectiveness — not vulnerability scanning, and not incident response.

**Authorization is a hard prerequisite for everything below.** Jump to [Authorization Gate](#authorization-gate) before doing anything else.

---

## Table of Contents

- [When to Use](#when-to-use)
- [Authorization Gate](#authorization-gate)
- [Modes and Frameworks](#modes-and-frameworks)
- [The Engagement Planner Tool](#the-engagement-planner-tool)
- [Kill-Chain Phase Methodology](#kill-chain-phase-methodology)
- [Technique Scoring and Prioritization](#technique-scoring-and-prioritization)
- [Technique Inventory](#technique-inventory)
- [Choke Point Analysis](#choke-point-analysis)
- [OPSEC Risk Assessment](#opsec-risk-assessment)
- [Crown Jewel Targeting](#crown-jewel-targeting)
- [Attack Path Methodology](#attack-path-methodology)
- [Step-by-Step Procedure](#step-by-step-procedure)
- [Output Format](#output-format)
- [Conflict Resolutions](#conflict-resolutions)
- [Anti-Patterns](#anti-patterns)
- [Confidence and Unverified Claims](#confidence-and-unverified-claims)

---

## When to Use

**Use this skill when:**

- Planning a red team engagement of any size, from a half-day assumed-breach tabletop to a multi-week full-scope exercise.
- Selecting and sequencing MITRE ATT&CK techniques into a kill-chain-ordered plan.
- Identifying choke points — techniques that many attack paths to crown jewels pass through — to prioritize defensive hardening.
- Assessing OPSEC risk: which planned actions are likely to trigger blue-team detection.
- Defining crown jewels and success criteria for an exercise that has not started yet.
- Building an attack path graph from a starting access level to a target asset.

**Do NOT use this skill for:**

- **Vulnerability scanning or systematic exploitation of specific weaknesses** — that is penetration testing, a different discipline. Pen testing asks "what is broken"; red teaming asks "does detection and response work end to end."
- **Active incident management** — incident response is reactive containment of a confirmed incident. Red team activity should *trigger* IR procedures; that triggering is a success metric, not a failure.
- **Threat hunting on telemetry** — detecting attacker TTPs in existing logs is threat detection. Red teaming *generates* the TTPs that make hunting hypotheses testable.
- **Any engagement without signed authorization.** No exceptions, no "just this once," no testing a system you don't own.

---

## Authorization Gate

**All red team activities described here require written authorization**, obtained *before* any technique is executed. This is a legal requirement, not a procedural formality. Unauthorized use of these techniques is a criminal offense under the CFAA (US), the Computer Misuse Act (UK), and equivalent laws in essentially every jurisdiction.

Required artifacts, all of them before execution:

1. Signed Rules of Engagement (RoE) with defined scope and an explicit out-of-scope list.
2. Written executive or CISO authorization.
3. Emergency stop contact and an escalation path that someone answers at 03:00.
4. A deconfliction process with the SOC / blue team — they need a way to reach you when they see the activity, and you need a way to confirm "that's us."

The `engagement_planner.py` tool refuses to produce any output without the `--authorized` flag. **That flag must reflect a real signed RoE.** Passing `--authorized` without one does not make the activity legal; it only silences a check that exists to protect you.

Destructive/impact techniques (any `T14xx`) and credential capture each require *additional specific written authorization* beyond the base RoE. The tool lists these in `required_authorizations` when relevant tactics are selected.

---

## Modes and Frameworks

This skill consolidates one source skill (`red-team`), which carried several distinct frameworks. Each is preserved as a named mode because they solve different problems and are genuinely complementary — none subsumes another.

| Mode | What it solves | When to reach for it |
|------|----------------|---------------------|
| **A. Engagement Planner** *(from red-team)* | Turn a technique list + access level + crown jewels into a scored, phased plan with choke points and OPSEC risks | Any engagement bigger than a single technique; the default starting point |
| **B. Attack Path Graph** *(from red-team)* | Map all viable routes from starting position to a crown jewel, and find the nodes with highest defensive leverage | Choosing *which* paths to test, and briefing defenders on coverage gaps |
| **C. Choke Point Analysis** *(from red-team)* | Find techniques whose detection covers many attack paths at once | Prioritizing detection-rule development and monitoring density |
| **D. OPSEC Checklist** *(from red-team)* | Decide per-technique whether a less-detectable alternative is warranted *within scope* | Before advancing to each phase; note Mode D serves Mode A, not the other way round |
| **E. Crown Jewel Targeting** *(from red-team)* | Define engagement success criteria as concrete assets | During RoE negotiation, before any technique is selected |

**Mode ordering matters in one direction only:** Mode E must run before Mode A. You cannot score an attack path (Mode B) or build a plan (Mode A) without knowing which assets define success. Everything else can be interleaved.

---

## The Engagement Planner Tool

`scripts/engagement_planner.py` builds a scored, kill-chain-ordered attack plan from technique selection, access level, and crown jewel targets.

```bash
# Basic engagement plan — external access, external-legal techniques only
python3 scripts/engagement_planner.py \
  --techniques T1566,T1190,T1078 \
  --access-level external \
  --authorized --json

# Internal network access with crown jewel targeting
python3 scripts/engagement_planner.py \
  --techniques T1059,T1078,T1021,T1550,T1003 \
  --access-level internal \
  --crown-jewels "Database,Active Directory,Payment Systems" \
  --authorized --json

# Credentialed (assumed breach) scenario with scale
python3 scripts/engagement_planner.py \
  --techniques T1059,T1078,T1021,T1550,T1003,T1486,T1048 \
  --access-level credentialed \
  --crown-jewels "Domain Controller,S3 Data Lake" \
  --target-count 50 \
  --authorized --json

# List all 39 supported MITRE ATT&CK techniques with their scores
python3 scripts/engagement_planner.py --list-techniques
```

> **Scope violations are easy to hit and the tool will tell you.** Requesting
> `--techniques T1059,T1078,T1003 --access-level external` looks reasonable but exits 2:
> `T1059` and `T1003` require an `internal` starting position. From `external`, only
> `initial_access`-class techniques are in scope. To plan the full kill chain, use
> `--access-level internal` (foothold assumed) or `--access-level credentialed` (assumed breach).

### Access Level Definitions

| Level | Starting Position | Techniques Available |
|-------|-------------------|----------------------|
| `external` | No internal access — internet only | External-facing techniques only (T1190, T1566, T1110, T1078 via credential stuffing) |
| `internal` | Network foothold — no valid credentials | Internal recon, lateral movement prep; blocked from `local_admin`/`domain_admin`-class techniques |
| `credentialed` | Valid credentials obtained (assumed breach) | Full kill chain including priv-esc, lateral movement, impact |

The tool enforces the hierarchy `external` < `internal` < `credentialed` and rejects techniques whose required level exceeds the engagement's starting level.

### Exit Codes

| Code | Meaning |
|------|---------|
| 0 | Plan generated; all requested techniques resolved and in scope |
| 1 | Missing `--authorized`; no techniques specified; **or one or more technique IDs could not be resolved** (typo or unsupported ID) |
| 2 | Scope violation — a technique requires a higher access level than the plan specifies |

> **Note** — exit code 1 on unresolvable technique IDs is a correction. In the source skill, an unknown ID was silently dropped from the plan and the tool exited 0, which produced under-scoped plans that looked complete. The plan JSON is still emitted so the valid subset is visible; check `engagement_summary.techniques_not_found` when you see exit 1.

### Tool Limitations (verify by hand)

The tool is a planning aid, not an oracle. Three things it does **not** do:

1. **It does not check prerequisite satisfiability.** It validates a technique's `access_level` but never confirms that the *other selected techniques* actually supply that technique's prerequisites. A plan containing `T1003` (requires `privilege_escalation`) with no privilege-escalation technique selected will pass. Run a manual sanity pass over prerequisites before presenting the plan.
2. **Its choke point output is deliberately over-inclusive when crown jewels are given** — see [Choke Point Analysis](#choke-point-analysis).
3. **Its duration estimate is a crude heuristic**: `max(3.0, Σ(detection_risk × 2) + phases × 0.5)` days, scaled by `1 + (target_count − 1) × 0.2`. Treat it as a floor for scheduling conversations, not an estimate.

---

## Kill-Chain Phase Methodology

The planner orders selected techniques into the ATT&CK tactic sequence. Phases are executed in order; each phase builds the foundation the next one depends on.

| Order | Phase | MITRE Tactic | Representative techniques |
|-------|-------|--------------|---------------------------|
| — | Reconnaissance | TA0043 | T1595, T1596, T1598 *(not modeled by the tool — pre-engagement)* |
| — | Resource Development | TA0042 | T1583, T1588 *(not modeled by the tool — pre-engagement)* |
| 1 | Initial Access | TA0001 | T1190, T1566, T1078 |
| 2 | Execution | TA0002 | T1059, T1047 |
| 3 | Persistence | TA0003 | T1053, T1543, T1136 |
| 4 | Privilege Escalation | TA0004 | T1068, T1548, T1134 |
| 5 | Defense Evasion | TA0005 | T1055, T1562, T1070 |
| 6 | Credential Access | TA0006 | T1003, T1110, T1558 |
| 7 | Discovery | TA0007 | T1082, T1083, T1057 |
| 8 | Lateral Movement | TA0008 | T1021, T1550, T1534 |
| 9 | Collection | TA0009 | T1074, T1560, T1530 |
| 10 | Command and Control | TA0011 | T1105, T1071 |
| 11 | Exfiltration | TA0010 | T1048, T1041 |
| 12 | Impact | TA0040 | T1486, T1491, T1498 |

The tool models the 12 ordered tactics; Reconnaissance and Resource Development happen before planning and are handled outside it.

### Phase Execution Principles

- Complete each phase before advancing, **unless** the RoE specifies an assumed-breach scenario that starts mid-chain.
- **Do not skip persistence before lateral movement.** Persistence is operational continuity: if a single foothold is detected and removed, the engagement ends instead of continuing. Skipping it converts a detection into a total loss.
- Within a phase, the tool lists techniques in descending effort score (most detectable first). This is a *presentation* ordering for review, not an execution recommendation — the sequence you actually run is a judgement call about your OPSEC posture for this engagement.

---

## Technique Scoring and Prioritization

Techniques are scored by effort — how hard they are to execute without triggering detection.

### Effort Score Formula

```
effort_score = detection_risk × (prerequisite_count + 1)
```

- `detection_risk`: 0.0–1.0 (0 = trivial to execute undetected, 1 = near-certain to be detected)
- `prerequisite_count`: number of earlier techniques that must succeed first

**Lower effort score = easier to execute without triggering detection.** A path's total effort score is the sum of its techniques' effort scores.

The values below are the tool's embedded scores. This table is generated from `MITRE_TECHNIQUES` in `scripts/engagement_planner.py` — if the two ever disagree, **the tool is correct** and this table is stale.

---

## Technique Inventory

39 techniques. `Effort` is computed, `Access` is the minimum starting level required.

| ID | Name | Tactic | Det. Risk | Prereqs | Effort | Access |
|----|------|--------|----------:|--------:|-------:|--------|
| T1003 | OS Credential Dumping | credential_access | 0.90 | 2 | 2.70 | internal |
| T1003.001 | LSASS Memory | credential_access | 0.95 | 2 | 2.85 | credentialed |
| T1021 | Remote Services | lateral_movement | 0.60 | 2 | 1.80 | internal |
| T1021.002 | SMB/Windows Admin Shares | lateral_movement | 0.70 | 2 | 2.10 | internal |
| T1021.006 | Remote Services: WinRM | lateral_movement | 0.65 | 2 | 1.95 | internal |
| T1041 | Exfiltration Over C2 Channel | exfiltration | 0.65 | 2 | 1.95 | internal |
| T1048 | Exfiltration Over Alternative Protocol | exfiltration | 0.50 | 2 | 1.50 | internal |
| T1048.003 | Exfiltration Over Unencrypted Non-C2 Protocol | exfiltration | 0.55 | 3 | 2.20 | internal |
| T1053 | Scheduled Task/Job | persistence | 0.60 | 1 | 1.20 | internal |
| T1053.005 | Scheduled Task/Job: Scheduled Task | persistence | 0.50 | 1 | 1.00 | internal |
| T1055 | Process Injection | defense_evasion | 0.85 | 1 | 1.70 | internal |
| T1057 | Process Discovery | discovery | 0.25 | 1 | 0.50 | internal |
| T1059 | Command and Scripting Interpreter | execution | 0.70 | 1 | 1.40 | internal |
| T1059.001 | PowerShell | execution | 0.80 | 1 | 1.60 | internal |
| T1068 | Exploitation for Privilege Escalation | privilege_escalation | 0.80 | 1 | 1.60 | internal |
| T1070 | Indicator Removal | defense_evasion | 0.75 | 1 | 1.50 | internal |
| T1074.001 | Data from Local System | collection | 0.45 | 3 | 1.80 | internal |
| T1078 | Valid Accounts | initial_access | 0.30 | 0 | 0.30 | external |
| T1078.002 | Valid Accounts: Domain Accounts | lateral_movement | 0.40 | 2 | 1.20 | internal |
| T1078.004 | Valid Accounts: Cloud Accounts | initial_access | 0.30 | 0 | 0.30 | external |
| T1082 | System Information Discovery | discovery | 0.20 | 1 | 0.40 | internal |
| T1083 | File and Directory Discovery | discovery | 0.30 | 1 | 0.60 | internal |
| T1098 | Account Manipulation | persistence | 0.60 | 2 | 1.80 | credentialed |
| T1105 | Ingress Tool Transfer | command_and_control | 0.55 | 1 | 1.10 | internal |
| T1110 | Brute Force | credential_access | 0.75 | 0 | 0.75 | external |
| T1136 | Create Account | persistence | 0.70 | 1 | 1.40 | internal |
| T1190 | Exploit Public-Facing Application | initial_access | 0.50 | 0 | 0.50 | external |
| T1195 | Supply Chain Compromise | initial_access | 0.20 | 0 | 0.20 | external |
| T1218 | System Binary Proxy Execution | defense_evasion | 0.60 | 1 | 1.20 | internal |
| T1484 | Domain Policy Modification | privilege_escalation | 0.85 | 2 | 2.55 | credentialed |
| T1486 | Data Encrypted for Impact | impact | 0.99 | 2 | 2.97 | credentialed |
| T1530 | Data from Cloud Storage | collection | 0.40 | 1 | 0.80 | internal |
| T1543.003 | Create or Modify System Process: Windows Service | persistence | 0.55 | 1 | 1.10 | internal |
| T1550 | Use Alternate Authentication Material | lateral_movement | 0.60 | 2 | 1.80 | internal |
| T1550.002 | Pass the Hash | lateral_movement | 0.60 | 2 | 1.80 | internal |
| T1558.003 | Kerberoasting | credential_access | 0.65 | 1 | 1.30 | internal |
| T1562 | Impair Defenses | defense_evasion | 0.90 | 2 | 2.70 | credentialed |
| T1566 | Phishing | initial_access | 0.40 | 0 | 0.40 | external |
| T1566.001 | Spearphishing Attachment | initial_access | 0.50 | 0 | 0.50 | external |

---

## Choke Point Analysis

A choke point is a technique that many attack paths to crown jewels pass through, and for which no alternative technique achieves the same prerequisite state. Detecting a choke point detects every path through it, so hardening one has multiplied defensive value.

The tool flags choke points among your selected `credential_access` and `privilege_escalation` techniques. **Behavior worth knowing:** a technique is flagged when either (a) another selected technique lists its tactic as a prerequisite, or (b) crown jewels are specified. Because of (b), **every** credential-access and privilege-escalation technique in the plan is flagged as a choke point whenever crown jewels are given — intentional, deliberately conservative. Rank the output by `dependent_technique_count` rather than treating every flag as equal priority.

### Choke Point Score

```
choke_point_score = (paths_through_node / total_paths_to_all_crown_jewels) × detection_risk
```

High score = high defensive leverage: one detection rule covers the most attack paths.

### Common Choke Points by Environment

| Environment | Common Choke Points | Detection Priority |
|-------------|--------------------|-------------------|
| Active Directory domain | T1003 (credential dump), T1558.003 (Kerberoasting) | Highest |
| AWS / cloud | T1078.004 (valid cloud accounts), `iam:PassRole` chains | Highest |
| Hybrid (on-prem + cloud) | T1078.002 (domain accounts), T1021.006 (WinRM), T1550.002 (Pass-the-Hash) | High |
| Containerized | T1610 (deploy container), T1611 (container escape) | High |

The AWS and container rows name techniques the tool does not model (`iam:PassRole` is an IAM action, not an ATT&CK technique; T1610/T1611 are not in the inventory). Use them as analytical guidance during planning, not as tool inputs.

---

## OPSEC Risk Assessment

OPSEC risk items identify actions likely to trigger detection or leave persistent artifacts. Each planned technique gets checked against the five questions below **before** the phase executes.

### OPSEC Checklist Before Each Phase

1. Is the technique in scope per the RoE?
2. Will it generate logs the blue team actively monitors?
3. Is there a less-detectable alternative that achieves the same objective?
4. If detected, does it reveal the full operation or only the current foothold?
5. Are cleanup artifacts defined for post-exercise removal?

### OPSEC Risk Registry

| Tactic | Primary OPSEC Risk | Likelihood | Mitigation (within scope) |
|--------|--------------------|-----------|---------------------------|
| credential_access | LSASS memory access logged by EDR | High | Use DCSync or Kerberoasting (T1558.003) instead of a direct LSASS dump |
| execution | PowerShell ScriptBlock logging enabled in most orgs | High | Use alternate execution (compiled binaries, COM objects) |
| lateral_movement | NTLM Event 4624 type 3 correlates source and destination | Medium | Use Kerberos; avoid NTLM over the wire |
| persistence | Scheduled task creation generates Event 4698 | Medium | Use less-monitored persistence (COM hijacking, DLL side-loading) within scope |
| exfiltration | Large outbound transfers trigger DLP | Medium | Stage, compress, and encrypt first; slow exfil (<100 KB/min) where stealth is required |
| collection | Staging directory access triggers file integrity monitoring | Low-Medium | Stage in user-writable directories not covered by FIM |

The tool also emits a set of engagement-level OPSEC risks covering C2 beacon jitter, infrastructure reuse per engagement, scanning during target business hours, known tool signatures in memory/disk, credential dumping without an EDR bypass assessment, unstaged large transfers, operating outside the authorized time window, and artifacts left in temp directories.

---

## Crown Jewel Targeting

Crown jewels are the high-value assets that define engagement success. Success is measured by **whether red team reaches the defined crown jewels**, not by vulnerability count.

| Crown Jewel Type | Target Indicators | Representative Attack Path |
|------------------|-------------------|---------------------------|
| Domain Controller | AD DS, NTDS.dit, SYSVOL | Kerberoasting → DCSync → Golden Ticket |
| Database servers | Production SQL, NoSQL, data warehouse | Lateral movement → DBA account → data staging |
| Payment systems | PCI-scoped network, card data vault | Network pivot → service account → exfiltration |
| Source code repositories | Internal Git, build systems | VPN → internal git → code signing keys |
| Cloud management plane | AWS management console, IAM admin | Phishing → credential → `AssumeRole` chain |

Crown jewels and success conditions are agreed in the RoE **before** the first technique executes. An engagement without them drifts into open-ended vulnerability hunting and cannot be declared a success or failure.

---

## Attack Path Methodology

An attack path is a directed graph: nodes are ATT&CK techniques or system states, edges are prerequisite relationships, and each edge is weighted with the destination technique's effort score. The analysis finds all paths from the starting access level to each crown jewel and identifies which nodes carry the highest betweenness centrality — the choke points.

### Node Types

| Node Type | Description | Example |
|-----------|-------------|---------|
| Starting state | Attacker's initial access level | `external`, `internal`, `credentialed` |
| Technique node | A MITRE ATT&CK technique | T1566.001, T1003.001, T1550.002 |
| Tactic state | State achieved after completing a tactic | `initial_access_achieved`, `persistence_established` |
| Crown jewel node | Target asset defining engagement success | Domain Controller, S3 Data Lake |

### Path Scoring

Each path is scored on three dimensions:

- **Total effort score** — sum of per-technique effort scores (lower = easier)
- **Choke point count** — how many choke points the path traverses
- **Detection probability** — product of per-technique detection risks

Lower effort + fewer choke points = path of least resistance.

### Example Attack Path Graph

```
external
  └─ T1566.001 (spearphishing attachment) → initial_access
       └─ T1059.001 (PowerShell) → execution
            └─ T1003.001 (LSASS dump) → credential_access [CHOKE POINT]
                 └─ T1550.002 (Pass-the-Hash) → lateral_movement
                      └─ T1078.002 (domain account) → privilege_escalation
                           └─ Crown Jewel: Domain Controller
```

### Effort-vs-Impact Matrix

Plot each candidate path to prioritize red team focus:

| Quadrant | Effort | Impact | Priority |
|----------|--------|--------|----------|
| High Priority | Low | High | Test first — easiest path to a critical asset |
| Medium Priority | Low | Low | Test after high priority |
| Medium Priority | High | High | Test — complex but high-value if successful |
| Low Priority | High | Low | Test last — costly and low-value |

**Effort** is the path's total effort score (lower = easier). **Impact** is the crown jewel value as defined in the RoE — Domain Controller highest, individual workstation lowest.

The full scoring algorithm, choke point weighting, and the effort-vs-impact matrix are in `references/attack-path-methodology.md`.

---

## Step-by-Step Procedure

### Procedure 1 — Quick Engagement Scoping (~30 minutes)

For scoping a focused exercise against a specific target.

1. List the technique inventory to see coverage options:
   ```bash
   python3 scripts/engagement_planner.py --list-techniques
   ```
2. Build a plan for the assumed starting position — here, a network foothold:
   ```bash
   python3 scripts/engagement_planner.py \
     --techniques T1566,T1190,T1059,T1003,T1021 \
     --access-level internal \
     --crown-jewels "Database Server" \
     --authorized --json
   ```
3. Review `choke_points` and `opsec_risks` in the output.
4. Sanity-check prerequisites by hand — the tool will not (see [Tool Limitations](#tool-limitations)).
5. Present the kill-chain phases to stakeholders for scope approval.

**Decision point:** if existing detection rules already cover the identified choke points, focus the exercise on the coverage gaps. If not, the choke points are the highest-value exercise targets.

### Procedure 2 — Full Red Team Engagement (multi-week)

**Week 1 — Planning**

1. Define crown jewels and success criteria with stakeholders (Mode E).
2. Sign the RoE: scope, timeline, out-of-scope exclusions, emergency contact, deconfliction process.
3. Build the engagement plan with the planner (Mode A); run Mode B attack path analysis to select *which* paths to test.
4. Review OPSEC risks for each phase (Mode D).

**Week 2 — Execution, external phase**

1. Reconnaissance and target profiling.
2. Initial access attempts (phishing, exploit public-facing application).
3. Document each technique executed with timestamps — contemporaneously, not retroactively.
4. Log all detection events to validate blue team coverage.

**Week 3 — Execution, internal phase**

1. Establish persistence if initial access was obtained.
2. Execute credential access techniques — the choke points.
3. Lateral movement toward crown jewels.
4. Document when and how each crown jewel was reached, or where the path failed.

**Week 4 — Reporting**

1. Compile findings: techniques executed, detection rates, crown jewels reached.
2. Map findings to detection gaps.
3. Produce remediation recommendations prioritized by choke point impact.
4. **Remove all artifacts** — persistence mechanisms, created accounts, modified configurations, staged data. Deliver the read-out to security leadership only after cleanup is verified.

### Procedure 3 — Assumed Breach Tabletop

Simulate a compromised credential scenario for rapid detection testing.

```bash
# Assumed breach — credentialed starting position
python3 scripts/engagement_planner.py \
  --techniques T1059,T1078,T1021,T1550,T1003,T1048 \
  --access-level credentialed \
  --crown-jewels "Active Directory,S3 Data Bucket" \
  --target-count 20 \
  --authorized --json | python3 -m json.tool
```

Run the same technique set across all three access levels to compare path options:

```bash
for level in external internal credentialed; do
  echo "=== ${level} ==="
  python3 scripts/engagement_planner.py \
    --techniques T1059,T1078,T1003,T1021 \
    --access-level "${level}" \
    --authorized --json
done
```

---

## Output Format

The tool emits JSON with this structure (plain-text output when `--json` is omitted):

```json
{
  "engagement_summary": {
    "access_level": "internal",
    "crown_jewels": ["Database", "Active Directory"],
    "target_count": 1,
    "techniques_requested": 5,
    "techniques_valid": 5,
    "techniques_not_found": [],
    "estimated_duration_days": 8.2
  },
  "phases": [
    { "phase": "initial_access", "techniques": [ { "id": "T1078", "name": "Valid Accounts",
      "tactic": "initial_access", "detection_risk": 0.3, "prerequisites": [],
      "effort_score": 0.3 } ] }
  ],
  "choke_points": [ { "technique_id": "T1003", "technique_name": "OS Credential Dumping",
    "tactic": "credential_access", "dependent_technique_count": 2,
    "dependent_techniques": ["T1021", "T1550"], "crown_jewel_relevant": true,
    "note": "Blocking this technique disrupts the downstream kill-chain. Priority hardening target." } ],
  "opsec_risks": [ { "risk": "...", "severity": "high", "mitigation": "...", "relevant_tactics": [] } ],
  "scope_violations": [],
  "required_authorizations": [ "Signed Rules of Engagement (RoE) document", "..." ]
}
```

Fields to always surface when presenting a plan: `techniques_valid` vs `techniques_requested` (any gap means dropped techniques), `scope_violations` (exit 2), `techniques_not_found` (exit 1), `choke_points` ranked by `dependent_technique_count`, and `required_authorizations` — the last one doubles as the RoE checklist.

---

## Conflict Resolutions

Contradictions found within the source skill, and how each was resolved.

**C1 — Kill-chain phase count was stated three different ways.** The source said "eight kill-chain phases" in prose, listed 11 phases in its table (omitting Defense Evasion, Discovery, and Command and Control), while the tool orders 12 tactics. *Resolution:* the tool's 12-tactic order is authoritative because it is what the planner actually emits; the table above lists all 12 plus the two pre-engagement tactics the tool does not model. **Confidence: high** — verified directly against `KILL_CHAIN_PHASE_ORDER`.

**C2 — Detection-risk and effort values diverged between the documentation tables and the tool's embedded inventory.** For example T1059.001 was 0.70 in the reference table but 0.80 in the tool; T1003.001 was 0.80 vs 0.95; T1486 was 0.90 (effort 2.70, from 3 prerequisites) vs 0.99 with 2 prerequisites. *Resolution:* the tool's values govern, because the tool computes the plans users actually receive, and documentation that disagrees with the tool produces false expectations. The inventory table above is generated from the tool, so the two cannot drift. Where the old tables stated a different number, the tool's number wins and the doc number is dropped. **Confidence: high** for the resolution rule; **medium** for the individual values themselves, which are analyst judgments, not measured data (see [Confidence](#confidence-and-unverified-claims)).

**C3 — Documented example commands referenced techniques the tool did not support.** `T1550` appeared in three documented example commands and in the attack-path graph, but was absent from the inventory, so the examples silently produced plans missing a technique and exited 0. *Resolution:* added `T1550` and `T1550.002` to the inventory plus the other techniques the methodology documents (T1558.003, T1110, T1078.002, T1021.006, T1074.001, T1048.003, T1053.005, T1543.003) — 29 → 39 techniques. Verified: the previously broken example now resolves 5/5. **Confidence: high** — verified by execution.

**C4 — Exit code 1 was documented as covering "invalid technique" but the code never exited 1 for one.** Unknown IDs went into `techniques_not_found` and the tool exited 0, silently under-scoping plans. *Resolution:* changed the code to match the documented contract — unresolvable IDs now exit 1, with the plan still emitted so the valid subset stays visible. **Confidence: high** — verified by execution (T9999 → exit 1, scope violation → exit 2, valid plan → exit 0).

**C5 — The reference claimed the tool checks prerequisite reachability; it does not.** The documented scope-violation mechanism described flagging techniques whose prerequisites are unreachable from the access level, citing Pass-the-Hash from `external` as the example. The actual code only compares a technique's `access_level` against the hierarchy. *Resolution:* the code is the truth; the claim is corrected and the gap is documented in [Tool Limitations](#tool-limitations) with an instruction to sanity-check prerequisites manually. **Confidence: high** — read directly from `build_engagement_plan`.

**C6 — Choke point definition vs choke point behavior.** The definition requires a technique to be required by *multiple* paths, but the tool flags every `credential_access` and `privilege_escalation` technique whenever crown jewels are given, regardless of dependent count. *Resolution:* behavior preserved (conservative over-inclusion is the safer failure mode for a defensive-leverage analysis) but now stated explicitly, with guidance to rank output by `dependent_technique_count`. **Confidence: medium** — over-inclusion is deliberate but unvalidated against real engagement data.

**C7 — Tension between OPSEC mitigation and anti-pattern #4.** OPSEC guidance recommends less-detectable alternatives, while anti-pattern #4 warns that avoiding all detectable techniques produces an unrealistic engagement that validates nothing. *Resolution:* both are conditionally true. **Use OPSEC mitigation when** a specific technique's detection risk would end the engagement prematurely without teaching the blue team anything. **Use the detectable technique when** the point of the exercise is to test whether that specific detection fires. The RoE's objectives decide which; the choice should be made per technique, not globally. **Confidence: high** — this is the operationally correct reading of the source's own anti-pattern.

**C8 — Technique naming: "spearphishing link" vs "spearphishing attachment."** The source table called T1566.001 a link; the tool calls it an attachment, which matches MITRE (T1566.001 is Spearphishing Attachment; T1566.002 is the link variant). *Resolution:* tool naming kept. **Confidence: high.**

**C9 — Two documented example commands were scope violations.** The source's opening example (`T1059,T1078,T1003 --access-level external`) and its Procedure 1 example (`T1566,T1190,T1059,T1003,T1021 --access-level external`) both requested `internal`-level techniques from an `external` starting position, so they exited 2 and produced a plan missing those techniques. Verified against the unmodified source skill. *Resolution:* both examples corrected (external examples now use only external-legal techniques; full-chain examples use `internal`/`credentialed`), and a note added explaining how scope violations arise. **Confidence: high** — verified by execution before and after.

---

## Anti-Patterns

1. **Operating without written authorization.** Unauthorized red team activity against any system you don't own or have explicit permission to test is a criminal offense. `--authorized` must reflect a real signed RoE; passing the flag does not create authorization. Authorization must predate execution.
2. **Skipping kill-chain phase ordering.** Jumping straight to lateral movement without persistence means one detection wipes out the entire foothold. Each phase builds the foundation for the next.
3. **Not defining crown jewels before starting.** Engagements without defined success criteria drift into open-ended vulnerability hunting and cannot be evaluated. Crown jewels and success conditions are agreed in the RoE before the first technique executes.
4. **Ignoring OPSEC risks in the plan.** Red team exercises exist to test blue team detection. Deliberately avoiding *all* detectable techniques produces an unrealistic engagement that validates nothing. Use OPSEC risks to understand detection exposure, not to avoid it entirely. See conflict C7 for the per-technique decision rule.
5. **Failing to document executed techniques in real time.** Retroactive documentation is unreliable. Log each technique, timestamp, and outcome as it happens; post-engagement reporting must rest on contemporaneous records.
6. **Not cleaning up artifacts post-exercise.** Persistence mechanisms, created accounts, modified configurations, and staged data must be removed after completion. Left-behind red team artifacts are permanent security risks and get confused with real attacker activity.
7. **Treating the path of least resistance as the only path.** Attackers adapt. Test multiple paths including higher-effort routes that may evade detection. Validating that the easiest path is detected is necessary but not sufficient.
8. **Trusting the plan's prerequisite chain without review.** The tool does not verify that selected techniques actually supply each other's prerequisites (C5). A plan that looks complete can have a broken chain. Review prerequisites before presenting.
9. **Reusing C2 infrastructure across engagements.** Provision fresh infrastructure per engagement; never reuse domains or IPs. Reused infrastructure is how prior targets get burned and how current activity gets attributed early.

---

## Confidence and Unverified Claims

**Overall confidence in this skill: high** for structure, methodology, and tool behavior; **medium** for the numeric scoring values.

Labelled per the discipline:

- **High** — the tool's behavior: exit codes, phase ordering, scope-violation logic, choke point flagging, JSON structure. All verified by execution or by reading the source, not inferred. Also high: the authorization requirement (a legal fact, not an opinion), the kill-chain tactic order, and conflict resolutions C1–C5, C8 and C9, each of which was settled against executable code.

- **Medium** — the choke point over-inclusion decision (C6) and C7's per-technique split. Both are defensible readings and internally coherent, but neither is validated against real engagement outcomes. C6 in particular is a judgement call that a different practitioner might resolve the other way (strict multi-path requirement) with a small code change.

- **Low / unverified** — the specific `detection_risk` numbers. These are analyst judgments embedded in the source skill, presented as decimal precision they do not earn. A `detection_risk` of 0.80 for PowerShell is not a measurement from any dataset; it is an ordering argument wearing a float. The values are useful for *relative* prioritization — which is all the formula needs — and should never be presented to a client as a calibrated probability. If a plan's go/no-go decision hinges on a specific number, treat it as low confidence and justify the decision qualitatively.

- **Unverified factual claims retained:** the specific Windows event IDs (4624 type 3 for NTLM lateral movement, 4698 for scheduled task creation) and the DLP/`<100 KB/min` slow-exfil threshold are stated as in the source. They are consistent with standard practice but were not independently verified here. No web search was needed to resolve any conflict — every contradiction was internal to the family and settled against the tool.
