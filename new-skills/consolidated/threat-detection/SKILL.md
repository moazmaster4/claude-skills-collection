---
name: threat-detection
version: 2.0.0
description: >-
  Use when hunting for threats that evaded automated controls, analyzing or sweeping IOCs,
  detecting behavioral anomalies in telemetry, scoring threat-hunt hypotheses, or mapping
  signals to MITRE ATT&CK. Covers hypothesis-driven threat hunting, IOC sweep generation with
  per-type freshness checks, z-score anomaly detection against a computed baseline, and
  deception/honeypot signal handling. Trigger phrases: "threat hunt", "hunt for threats",
  "is this host compromised", "sweep these IOCs", "IOC analysis", "anomaly in telemetry",
  "behavioral anomaly", "beaconing detection", "lateral movement detection", "pass-the-hash",
  "LOLBin abuse", "ransomware hunt", "MITRE ATT&CK coverage gaps".
metadata:
  domain: engineering
  category: security-operations
  consolidated_from: threat-detection
  tools:
    - scripts/threat_signal_analyzer.py
  references:
    - references/hunt-playbooks.md
---

# Threat Detection

Proactive discovery of attacker activity through hypothesis-driven hunting, IOC analysis, and
behavioral anomaly detection — finding threats **before** alerts fire.

This is **not** incident response, red teaming, or cloud posture management. Those are separate
skills (see [Cross-References](#cross-references)). This skill is about finding threats that have
already evaded automated controls.

---

## When to Use

**Use this skill when:**

- A new threat intelligence report, CVE, or adversary TTP publication lands and you need to check
  whether it is present in your environment.
- You have IOCs (IPs, domains, hashes, URLs, mutexes) and need to plan a sweep across log sources.
- You have telemetry and need statistical anomaly detection against a behavioral baseline.
- You are building or reviewing a threat hunting program and need hypothesis prioritization.
- You need to map existing alert coverage to MITRE ATT&CK tactics to find detection gaps.
- A deception asset (honeypot credential, honey file, honey token) fired and needs triage.

**Do NOT use this skill when:**

- An incident is already declared and needs containment — that is
  [incident-response-management](../incident-response-management/SKILL.md).
- You need to simulate attacks to test defenses — that is
  [red-team-engagement](../red-team-engagement/SKILL.md).
- You are auditing cloud IAM/S3/network posture — that is
  [cloud-security-audit](../cloud-security-audit/SKILL.md).
- You are testing an application for exploitable vulnerabilities — that is
  [penetration-testing](../penetration-testing/SKILL.md).

**Prerequisites:** read access to SIEM/EDR telemetry, endpoint logs, and network flow data. Hunting
hypotheses must be scoped to the environment before execution.

---

## Modes and Frameworks

All modes below originate from the consolidated `threat-detection` skill. The
`threat_signal_analyzer.py` tool operationalizes modes 1–3.

| Mode | Purpose | Method |
|------|---------|--------|
| **1. Hypothesis-Driven Hunt** | Prioritize what to hunt for | Weighted scoring of hypotheses against MITRE ATT&CK coverage |
| **2. IOC Sweep** | Turn indicators into a sweep plan | Per-type freshness filtering + log-source mapping |
| **3. Anomaly Detection** | Find deviations without signatures | Z-score against a 14-day behavioral baseline |
| **4. Playbook Hunting** | Execute a repeatable hunt | Pre-built playbooks with confirmation criteria (see `references/hunt-playbooks.md`) |
| **5. Deception Signal** | High-fidelity triage | Honeypot hits bypass scoring — automatic SEV2 |

---

## 1. Hypothesis-Driven Hunt

Structured threat hunting is a five-step loop:

**hypothesis → data source identification → query execution → finding triage → feedback to detection engineering**

Every hunt must start with a testable hypothesis scoped to one or two ATT&CK techniques (see
[Anti-Patterns](#anti-patterns) #1).

### Scoring Factors

| Factor | Weight | Question it answers |
|--------|--------|--------------------|
| Actor relevance | ×3 | How closely does this TTP match known threat actors in your sector? |
| Control gap | ×2 | How many of your existing controls would miss this behavior? |
| Data availability | ×1 | Do you have the telemetry needed to test this hypothesis? |

Each factor is scored 0–3.

### Priority Score Formula

> **`priority_score = base_score + (actor_relevance × 3) + (control_gap × 2) + (data_availability × 1)`**
>
> where **`base_score = (matched_keywords × 2) + (matched_tcodes × 3)`**

`matched_keywords` and `matched_tcodes` are derived from the hypothesis text: the analyzer matches
known hunt keywords (e.g. `wmi`, `pth`, `lolbin`, `beacon`, `ransomware`) and any ATT&CK T-codes
(T\d{4} or T\d{4}.\d{3}) written in the hypothesis. A richly specified hypothesis therefore scores
higher than a vague one. Run `--list-techniques` to see every recognized keyword.

### Thresholds and Exit Codes

| Priority score | Band | Tool exit code | Action |
|----------------|------|----------------|--------|
| < 5 | Low | 0 | Record; do not hunt now |
| 5–7 | Medium | 1 | Schedule into the next hunt cycle |
| ≥ 8 | High | 2 | Escalate to full hunt now |

`pursue_recommendation` in the JSON output is `true` at score ≥ 5.

### High-Value Hunt Hypotheses by Tactic

| Hypothesis | MITRE ID | Data Sources | Priority Signal |
|-----------|----------|--------------|-----------------|
| WMI lateral movement via remote execution | T1047 | WMI logs, EDR process telemetry | WMI process spawned from WINRM, unusual parent-child chain |
| LOLBin execution for defense evasion | T1218 | Process creation, command-line args | certutil.exe, regsvr32.exe, mshta.exe with network activity |
| Beaconing C2 via jitter-heavy intervals | T1071.001 | Proxy logs, DNS logs | Regular interval outbound connections ±10% jitter |
| Pass-the-Hash lateral movement | T1550.002 | Windows security event 4624 type 3 | NTLM auth from unexpected source host to admin share |
| LSASS memory access | T1003.001 | EDR memory access events | OpenProcess on lsass.exe from non-system process |
| Kerberoasting | T1558.003 | Windows event 4769 | High volume TGS requests for service accounts |
| Scheduled task persistence | T1053.005 | Sysmon Event 1/11, Windows 4698 | Scheduled task created in non-standard directory |

For the full query approach, confirmation criteria, and false-positive sources for these hypotheses,
see [`references/hunt-playbooks.md`](references/hunt-playbooks.md).

---

## 2. IOC Sweep

IOC analysis determines whether indicators are fresh, maps them to required sweep targets, and
filters stale data that generates false positives.

### IOC Types, Staleness Thresholds, and Sweep Targets

| IOC Type | Staleness Threshold | Sweep Target | MITRE Coverage |
|---------|--------------------|--------------|----|
| IP addresses | 30 days | Firewall logs, NetFlow, proxy logs | T1071, T1105 |
| Domains | 30 days | DNS resolver logs, proxy logs | T1568, T1583 |
| File hashes | 90 days | EDR file creation, AV scan logs | T1105, T1027 |
| URLs | 14 days | Proxy access logs, browser history | T1566.002 |
| Mutex names | 180 days | EDR runtime artifacts | T1055 |

**Why the thresholds differ:** URLs and domains decay fastest (attacker infrastructure rotates);
file hashes of malware samples remain valid far longer; mutex/runtime artifacts persist longest.
The analyzer enforces these per-type thresholds — a single batch date is compared against each
type's own threshold, so a 60-day-old batch correctly keeps its hashes (90d) while flagging its
URLs (14d) and IPs (30d) as stale.

### Staleness Handling

IOC types older than their threshold are flagged `stale` and reported in `stale_types`. Running
sweeps against stale indicators inflates false positive rates and reduces SOC credibility. Refresh
IOC feeds from threat intelligence platforms (MISP, OpenCTI, commercial TI) before every hunt
cycle. If `--ioc-date` is omitted, freshness is not assessed and the tool says so explicitly.

### IOC File Format

```json
{
  "ips": ["1.2.3.4", "5.6.7.8"],
  "domains": ["malicious.example.com"],
  "hashes": ["abc123def456..."],
  "urls": ["https://evil.example/payload"],
  "mutexes": ["Global\\_MyMutex"]
}
```

Singular keys (`"ip"`, `"domain"`, ...) are also accepted.

### Coverage Score

`coverage_score` = represented IOC types ÷ 7 supported types (ip, domain, hash, url, mutex, email,
user_agent). Below 0.5 the tool recommends supplementing the feed while beginning a partial sweep.

---

## 3. Anomaly Detection

Statistical anomaly detection identifies behavior that deviates from established baselines without
relying on known-bad signatures.

### Z-Score Thresholds

| Z-Score | Classification | Response |
|---------|---------------|----------|
| < 2.0 (absolute) | Normal | No action required |
| 2.0–2.9 | Soft anomaly | Log and monitor — increase sampling |
| ≥ 3.0 | Hard anomaly | Escalate to hunt analyst — investigate entity |

### Baseline Requirements

Effective anomaly detection requires **at least 14 days** of historical telemetry to establish a
valid baseline. Two ways to supply it:

- **Preferred — `--baseline-file`**: pass a JSON array of historical events; the analyzer computes
  mean and standard deviation from the `volume` values. This makes the 14-day requirement
  executable rather than aspirational, and records the provenance in `baseline_source`. Requires
  ≥ 10 usable volume points, otherwise it errors out (a deliberately enforced guardrail against
  statistically meaningless baselines).
- **Manual — `--baseline-mean` / `--baseline-std`**: supply the statistics yourself. Only use this
  when you have independently derived the values from ≥ 14 days of telemetry.

Baselines must be recomputed after security incidents, major infrastructure changes (cloud
migrations, new SaaS), and seasonal usage pattern changes (end of quarter, holidays).

### High-Value Anomaly Targets

| Entity Type | Metric | Anomaly Indicator |
|-------------|--------|--------------------|
| DNS resolver | Queries per hour per host | Beaconing, tunneling, DGA |
| Endpoint | Unique process executions per day | Malware installation, LOLBin abuse |
| Service account | Auth events per hour | Credential stuffing, lateral movement |
| Email gateway | Attachment types per hour | Phishing campaign spike |
| Cloud IAM | API calls per identity per hour | Credential compromise, exfiltration |

### Known Limitations of Anomaly Mode

- **One-sided by default.** Only positive deviations (volume spikes) are flagged, which suits the
  exfiltration/beaconing targets above. Pass `--negative` to also flag strong negative deviations
  — volume drops can indicate log clearing (T1070), process kills, or beacon teardown.
- **Time anomalies use the naive local hour.** Timestamps are not timezone-normalized. For
  multi-timezone estates, normalize all timestamps to a single reference timezone before running,
  or the 22:00–06:00 suspicious-hours heuristic will mislabel activity.

---

## 4. Playbook Hunting

Four pre-built playbooks in [`references/hunt-playbooks.md`](references/hunt-playbooks.md) define
the hypothesis, required data sources, query approach, **confirmation criteria**, and
false-positive sources:

1. **WMI-Based Lateral Movement** (T1047) — whitelist SCCM and monitoring service accounts
2. **LOLBin Execution** (T1218) — certutil/regsvr32/mshta/msiexec/wscript/rundll32 abuse patterns
3. **C2 Beaconing Detection** (T1071.001) — coefficient of variation < 0.10 on connection intervals
4. **Pass-the-Hash Lateral Movement** (T1550.002) — NTLM logon type 3 across 3+ hosts in 30 minutes

Confirmation criteria matter: they are what separate a hunt finding from a coincidence. Always
state the confirmation criteria before running the query.

---

## 5. Deception and Honeypot Integration

Deception assets generate high-fidelity alerts — any interaction with a honeypot is an unambiguous
signal requiring investigation.

| Asset Type | Placement | Signal | ATT&CK Technique |
|-----------|-----------|--------|-----------------|
| Honeypot credentials in password vault | Vault secrets store | Credential access attempt | T1555 |
| Honey tokens (fake AWS access keys) | Git repos, S3 objects | Reconnaissance or exfiltration | T1552.004 |
| Honey files (named: passwords.xlsx) | File shares, endpoints | Collection staging | T1074 |
| Honey accounts (dormant AD users) | Active Directory | Lateral movement pivot | T1078.002 |
| Honeypot network services | DMZ, flat network segments | Network scanning, service exploitation | T1046, T1190 |

**Honeypot alerts bypass the standard scoring pipeline — any hit is an automatic SEV2 until proven
otherwise.**

---

## MITRE ATT&CK Signal Prioritization

Each hunting hypothesis maps to one or more ATT&CK techniques. Techniques with multiple confirmed
signals in your environment are higher priority.

### Tactic Coverage Matrix

| Tactic | Key Techniques | Primary Data Source |
|--------|---------------|--------------------|
| Initial Access | T1190, T1566, T1078 | Web access logs, email gateway, auth logs |
| Execution | T1059, T1047, T1218 | Process creation, command-line, script execution |
| Persistence | T1053, T1543, T1098 | Scheduled tasks, services, account changes |
| Privilege Escalation | T1068, T1548 | Privilege use events, sudo logs |
| Defense Evasion | T1027, T1562, T1070 | Process hollowing, log clearing, encoding |
| Credential Access | T1003, T1558, T1110 | LSASS, Kerberos, auth failures |
| Discovery | T1082, T1087, T1018 | Process execution, auditd, network flow |
| Lateral Movement | T1550, T1021, T1534 | NTLM auth, remote services, internal spearphish |
| Collection | T1074, T1560, T1114 | Staging directories, archive creation, email access |
| Exfiltration | T1048, T1041, T1567 | Unusual outbound volume, DNS tunneling, cloud storage |
| Command & Control | T1071, T1572, T1568 | Beaconing, protocol tunneling, DNS C2 |
| Impact | T1486, T1485, T1490 | File modification bursts, shadow-copy deletion, backup tampering |

---

## Step-by-Step Procedure

### Workflow 1: Quick Hunt (30 Minutes)

For responding to a new threat intelligence report or CVE alert.

```bash
# 1. List recognized hunt keywords so you can phrase the hypothesis precisely
python3 scripts/threat_signal_analyzer.py --list-techniques

# 2. Score the hypothesis against environment context
python3 scripts/threat_signal_analyzer.py --mode hunt \
  --hypothesis "Exploitation of CVE-2026-12345 in Apache via WMI lateral movement" \
  --actor-relevance 2 --control-gap 3 --data-availability 2 --json

# 3. Build an IOC sweep list from threat intel
echo '{"ips": ["1.2.3.4"], "domains": ["malicious.tld"], "hashes": []}' > iocs.json
python3 scripts/threat_signal_analyzer.py --mode ioc --ioc-file iocs.json --ioc-date 2026-09-18 --json

# 4. Check for anomalies in the relevant telemetry
python3 scripts/threat_signal_analyzer.py --mode anomaly \
  --events-file web_events_24h.json --baseline-file last_14_days.json --json
```

**Escalation decision — escalate to a full hunt if ANY of these are true:**

1. Hunt priority score ≥ 8 (exit code 2), **or**
2. Any IOC sweep type matches in a log source (score ≥ 5 / exit 1 means schedule, not skip), **or**
3. Any hard anomaly (z ≥ 3.0, exit code 2), **or**
4. Any honeypot/deception asset hit (automatic SEV2).

### Workflow 2: Full Threat Hunt (Multi-Day)

**Day 1 — Hypothesis Generation:**
1. Review threat intelligence feeds for sector-relevant TTPs
2. Map the last 30 days of security alerts to ATT&CK tactics to identify gaps
3. Score the top 5 hypotheses with `--mode hunt`
4. Prioritize by score — start with the highest

**Day 2 — Data Collection and Query Execution:**
1. Pull relevant telemetry from SIEM (date range: last 14 days)
2. Run anomaly detection across entity baselines (`--baseline-file` from the 14-day window)
3. Execute IOC sweeps for all types fresh within their thresholds
4. Execute the relevant playbooks in `references/hunt-playbooks.md`

**Day 3 — Triage and Reporting:**
1. Triage all anomaly findings against playbook confirmation criteria — confirm or dismiss
2. Escalate confirmed activity to incident-response-management
3. Document new detection rules from hunt findings (closes the feedback loop)
4. Submit false-positive IOCs back to the TI provider

### Workflow 3: Continuous Monitoring (Automated)

Recurring anomaly detection against key entity baselines on a 6-hour cadence:

```bash
# Run every 6 hours — auto-escalate on exit code 2
python3 scripts/threat_signal_analyzer.py --mode anomaly \
  --events-file /var/log/telemetry/events_6h.json \
  --baseline-file /var/log/telemetry/baseline_14d.json \
  --json > /var/log/threat-detection/$(date +%Y%m%d_%H%M%S).json

# Alert on exit code 2 (hard anomaly)
if [ $? -eq 2 ]; then
  send_alert "Hard anomaly detected — threat_signal_analyzer"
fi
```

Recompute the baseline file at least every 14 days, and immediately after any incident or
infrastructure change.

---

## Output Format

All modes emit machine-readable JSON with `--json`. Key fields:

| Mode | Key fields |
|------|-----------|
| hunt | `priority_score`, `pursue_recommendation`, `tactics`, `data_sources_required`, `data_quality_check_required`, `score_breakdown` |
| ioc | `ioc_counts`, `sweep_plan` (per type: `count`, `targets`, `stale`, `staleness_threshold_days`), `stale_types`, `coverage_score`, `freshness_warning`, `recommended_action` |
| anomaly | `baseline_source`, `baseline_mean`, `baseline_std`, `hard_flag_count`, `soft_flag_count`, `time_anomaly_count`, `anomaly_events`, `top_anomalous_entities`, `risk_score`, `recommended_action` |

### Exit Codes

| Code | Meaning | Per-mode detail |
|------|---------|-----------------|
| 0 | No high-priority findings | hunt: score < 5 · ioc: fresh + coverage ≥ 0.5 · anomaly: no flags |
| 1 | Medium-priority signals | hunt: score 5–7 · ioc: stale types or coverage < 0.5 · anomaly: soft or time anomalies |
| 2 | High-priority confirmed findings | hunt: score ≥ 8 · anomaly: hard anomaly. **IOC mode never emits 2** — a sweep plan is not a confirmed finding |

---

## Conflict Resolutions and Changes from the Source Skill

This was a single-member family, so there were no sibling conflicts to arbitrate. The work was
**coherence verification**: the source SKILL.md and its own tool contradicted each other in five
places. Each resolution below is a decision rule, not just a patch.

1. **Documented `--list-techniques` flag did not exist** — invoking it crashed with an argparse
   error. *Resolution:* implemented the flag (prints the keyword → tactic → MITRE map and data
   sources). Keeping the documentation would have left a broken command in a runbook. **Confidence: high.**

2. **Hunt priority formula was documented as incomplete.** The SKILL.md stated
   `priority = actor×3 + control_gap×2 + data_availability×1` (max 18), but the tool also adds
   `base_score = keywords×2 + tcodes×3`, so the documented example scores 19 — above the documented
   ceiling. *Resolution:* kept the tool's fuller formula (keyword/T-code richness genuinely
   increases hunt value) and documented it in full, including `base_score`. **Confidence: high.**

3. **Three different escalation thresholds (5, 7, 8) appeared across the skill.** The tool's
   `pursue_threshold` was 5, the exit-code high band was ≥ 8, and Workflow 1 said "if hunt priority
   ≥ 7". *Resolution:* standardized on the tool's bands — pursue at ≥ 5, medium 5–7 (exit 1), high
   ≥ 8 (exit 2) — and rewrote the Workflow 1 escalation rule as a single decision list covering
   hunt score, IOC matches, hard anomalies, and honeypot hits. **Confidence: high.**

4. **IOC staleness: flat 30-day constant vs per-type threshold table.** The SKILL.md table
   specified 14/30/90/180-day thresholds per IOC type, but the tool applied one flat 30-day
   constant to the whole batch, and the prose plus anti-pattern #2 also asserted a flat 30 days.
   *Resolution (Multi-Hypothesis Engine):* the per-type table is the validated technique — hash
   IOCs genuinely remain actionable far beyond 30 days and URLs decay faster, so a flat constant
   produces both false sweeps and missed sweeps. Implemented per-type thresholds in the tool and
   reframed the flat "30 days" prose as the default for types without an explicit threshold. Kept
   anti-pattern #2's intent (do not sweep stale IOCs) with the per-type nuance. **Confidence: high** on the resolution; **medium** on the exact day values, which are practitioner convention rather than a standard.

5. **`mutex` was documented as a supported IOC type but the tool could not parse it** and had no
   sweep target for it. *Resolution:* added `mutex`/`mutexes` key handling and EDR runtime artifact
   sweep targets (T1055). Note this changes the coverage-score denominator from 6 to 7 supported
   types, so identical IOC files now report slightly lower breadth — the coverage score measures
   type breadth across all supported types, and exit 1 there is only an enrichment nudge.
   **Confidence: high.**

6. **`ransomware` keyword mapped to the `impact` tactic, which had no data sources** — so a
   ransomware hypothesis returned an empty data source list and always demanded a data quality
   check. *Resolution:* added `impact` data sources (EDR file modification, shadow copy, backup
   service, FIM). **Confidence: high.**

7. **Cross-references pointed at skill names that do not exist in this bundle** (`incident-response`,
   `red-team`, `cloud-security`, `security-pen-testing`). *Resolution:* repointed to the actual
   sibling skills and added `security-review` and `application-security` as related. **Confidence: high.**

8. **The 14-day baseline requirement was unenforceable** — the tool only accepted hand-typed
   mean/std, and anti-pattern #3 warned against skipping baselines. *Resolution:* added
   `--baseline-file` (computes mean/std from history, records provenance, enforces ≥ 10 points).
   Also added `--negative` (opt-in, default off) so strong volume drops — log clearing, process
   kills, beacon teardown — can be flagged instead of silently ignored. **Confidence: high** that these close real gaps; **medium** that the ≥ 10-point floor is the right cutoff.

9. **Time-anomaly hours were not timezone-normalized.** *Resolution:* documented as a known
   limitation with the normalization workaround rather than silently assuming a single-TZ estate.
   **Confidence: high.**

---

## Anti-Patterns

1. **Hunting without a hypothesis** — broad queries across all telemetry generate noise, not
   signal. Every hunt must start with a testable hypothesis scoped to one or two ATT&CK techniques.
2. **Using stale IOCs** — indicators older than their type's threshold generate false positives
   that train analysts to ignore alerts. Check freshness before sweeping; stale types are excluded
   from sweep generation.
3. **Skipping baseline establishment** — anomaly detection without a valid baseline alerts on
   normal high-volume days. Require ≥ 14 days of baseline data; prefer `--baseline-file` over
   hand-typed statistics.
4. **Hunting only known techniques** — hunting exclusively against documented ATT&CK techniques
   misses novel adversary behavior. Regularly include open-ended anomaly analysis that can surface
   unknown TTPs.
5. **Not closing the feedback loop to detection engineering** — hunt findings that confirm
   malicious behavior must produce new detection rules. Hunting that doesn't improve detection
   coverage has no lasting value.
6. **Treating every anomaly as a confirmed threat** — high z-scores indicate deviation from
   baseline, not confirmed malice. All anomalies require human triage against confirmation criteria
   before escalation.
7. **Ignoring honeypot alerts** — any interaction with a deception asset is a high-fidelity
   signal. Treating honeypot alerts as noise invalidates the entire deception investment.

---

## Confidence and Unverified Claims

**High confidence** (verified by reading the source skill and by executing the tool):

- The tool's three modes behave as documented in this file; all CLI examples have been executed.
- The five doc/tool contradictions listed above were real, and each fix has been tested.
- Exit-code semantics per mode are as described in the Output Format table.
- `--baseline-file`, `--negative`, `--list-techniques`, per-type staleness, mutex parsing, and the
  `impact` tactic's data sources all work as specified.

**Medium confidence:**

- The specific IOC staleness day values (14/30/90/180) are sound practitioner convention, not a
  published standard. Treat them as defaults to calibrate against your own false-positive rates.
- The ≥ 10-point floor for a computed baseline is a guardrail against statistically meaningless
  baselines, not a derived constant. The 14-day recommendation in the prose is the authoritative
  figure.
- Beaconing's "coefficient of variation < 0.10" threshold and the "±10% jitter" figure are
  heuristics from the source playbooks; real C2 frameworks vary, so treat them as triage filters
  rather than confirmations.

**Low confidence / unverified:**

- The MITRE ATT&CK technique IDs and tactic mappings in the tables come from the source skill and
  were not re-validated against the live ATT&CK STIX data. They are stable and widely known, but
  verify technique IDs against attack.mitre.org before putting them in a production detection rule.
- The specific Sysmon/Windows event IDs cited (1, 3, 11, 20, 4624, 4625, 4648, 4672, 4698) are
  standard but were not re-verified against Microsoft documentation in this pass.
- `risk_score` (`hard_flag_count / total_events`) is a crude ratio whose denominator includes
  events without a `volume` field. Use it for trend comparison, not as an absolute severity.

---

## Cross-References

| Skill | Relationship |
|-------|-------|
| [incident-response-management](../incident-response-management/SKILL.md) | Confirmed threats from hunting escalate here for triage and containment |
| [red-team-engagement](../red-team-engagement/SKILL.md) | Red team exercises generate realistic TTPs that inform hunt hypothesis prioritization |
| [cloud-security-audit](../cloud-security-audit/SKILL.md) | Cloud posture findings (open S3, IAM wildcards) create hunting targets for exfiltration TTPs |
| [penetration-testing](../penetration-testing/SKILL.md) | Pen test findings identify attack surfaces that threat hunting should monitor post-remediation |
| [security-review](../security-review/SKILL.md) | Code-level security review findings surface detection gaps that hunting can validate |
| [application-security](../application-security/SKILL.md) | Application threat models feed initial-access hypotheses |
