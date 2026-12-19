---
name: runbook-generation
description: Generate operational runbooks for services — SRE skeleton scaffolding, deployment/incident/DB-maintenance playbooks, rollback triggers, escalation ladders, and staleness detection. Use when a service has no runbook, runbooks are inconsistent across teams, on-call onboarding needs standardized ops docs, or a runbook must be produced from a service name in minutes.
version: 2.0.0
metadata:
  family: runbook-generation
  domain: engineering
  category: DevOps / Site Reliability Engineering
  tier: powerful
  source_members:
    - runbook-generator
  assets:
    - scripts/runbook_generator.py
    - references/runbook-templates.md
---

# Runbook Generation

Generate operational runbooks quickly from a service name, then customize for deployment, incident response, maintenance, and rollback workflows.

**Domain:** DevOps / Site Reliability Engineering

---

## When to Use

- A service has no runbook and needs a defensible baseline immediately.
- Existing runbooks are inconsistent across teams and need a shared shape.
- On-call onboarding requires standardized operations docs.
- You need repeatable runbook scaffolding for many new services at once.
- A runbook exists but has drifted — use the Staleness Detection mode to triage what is rotten.

Do **not** use this for: postmortem writing (that is a separate skill — this one only carries the post-incident *runbook update* step), or for generating actual deploy commands you have not verified. This skill produces structure and placeholders; it does not invent your infrastructure.

---

## Modes / Frameworks

Each mode is credited to its source member: **runbook-generator**.

### Mode 1 — CLI Skeleton Generation (runbook-generator)
The primary mode. Runs `scripts/runbook_generator.py` to emit a complete markdown runbook from a service name: metadata header (service / owner / environment / last-verified), Overview, Preconditions, Start, Stop, Health Checks, Deployment Checklist, Rollback, Incident Response, Escalation ladder (L1 on-call → L2 service owner → L3 leadership), and Post-Incident. Fastest path to a reviewable first draft.

### Mode 2 — Template-Guided Authoring (runbook-generator, `references/runbook-templates.md`)
Use the reference templates when the generic skeleton is the wrong shape. Four specialized templates are available (see Decision Rules for which to pick): Deployment, Incident Response, Database Maintenance, and Staleness Detection. See `references/runbook-templates.md` for the full text of each.

### Mode 3 — Quarterly Validation (runbook-generator)
The maintenance mode, not a generation mode: execute the runbook's commands in staging, validate expected outputs, test rollback paths, confirm contacts, and update the `Last verified` date. This is what keeps Modes 1–2 from rotting.

---

## Decision Rules (conflict resolutions)

- **CLI skeleton vs. template-guided authoring.** Both are conditionally true, not competing. Use the CLI skeleton when you need *breadth fast* across many services and the standard SRE shape fits. Use a specialized template when a service has a shape the skeleton gets wrong — e.g. a datastore needs backup/restore verification, migration sequencing, and lock-risk notes that the generic Deployment Checklist does not carry. Rule of thumb: default to the CLI skeleton; switch to a template the moment you find yourself deleting more sections than you keep.

- **`--environment production` default vs. "dry-run in staging."** Not a contradiction. The `environment` flag labels the runbook's *primary subject environment*; staging is where you *validate* the runbook. Always set the flag to the environment the runbook actually governs, and validate in a non-production environment regardless.

- **Which template when multiple fit.** A deployment is governed by the Deployment template; a failure during that deployment is governed by the Incident Response template. They chain, they do not compete — write the Deployment runbook first, then the Incident Response runbook against the same service, and cross-link them.

---

## Step-by-Step Procedure

1. **Gather the facts.** Collect the service name, owning team, primary environment, health endpoint, deploy command, and rollback command. Do not guess these — if you cannot source a real value, leave the placeholder and flag it.
2. **Generate the skeleton.**
   ```bash
   # Print to stdout
   python3 scripts/runbook_generator.py payments-api

   # Write a file
   python3 scripts/runbook_generator.py payments-api --owner platform --output docs/runbooks/payments-api.md
   ```
3. **Select the shape.** If a specialized template fits better than the generic skeleton, rebuild the relevant sections from `references/runbook-templates.md`.
4. **Replace every placeholder with verified commands.** Fill in service-specific commands, URLs, and contacts. Every command must be copy-pasteable and real on the target system.
5. **Add verification and rollback triggers.** After each critical step, add an expected-output check. Rollback must have an explicit trigger condition ("rollback if error rate > X% for Y minutes"), not just a procedure.
6. **Dry-run in staging.** Execute the commands. Any step that fails or produces unexpected output goes back to step 4.
7. **Store near the service code** in version control, not in a separate wiki that drifts.
8. **Wire up staleness detection.** Record which files the runbook references (deploy config, CI pipelines, schema migrations, runtime/env config) so a change to them triggers a review.
9. **Schedule quarterly validation** and set the expectation that the runbook is updated after every incident and postmortem.

---

## Output Format

The generated runbook is markdown with this fixed section order (emitted by `scripts/runbook_generator.py`):

```
# Runbook - <service>
  metadata block (Service / Owner / Environment / Last verified)
## Overview
## Preconditions
## Start Procedure
## Stop Procedure
## Health Checks
## Deployment Checklist
## Rollback
## Incident Response
## Escalation
## Post-Incident
```

Every procedure step is a numbered action; every commandable step carries a copy-pasteable ```bash``` block. Health checks follow critical steps rather than sitting only at the end.

---

## Common Pitfalls

- Missing rollback triggers or rollback commands.
- Steps without expected output checks.
- Stale ownership/escalation contacts.
- Runbooks never tested outside of incidents.

## Best Practices

1. Keep every command copy-pasteable.
2. Include health checks after every critical step.
3. Validate runbooks on a fixed review cadence (quarterly).
4. Update runbook content after incidents and postmortems.

---

## Confidence & Unverified Claims

**Confidence: high.** The member is internally coherent and its script was executed successfully during consolidation (generated a valid `payments-api` skeleton, exit 0). No factual claims required external verification — the skill describes a documentation workflow rather than asserting external facts, and its advice (rollback triggers, expected-output checks, staged validation) is standard SRE practice that is self-evidently sound.

Low-confidence items, none of which are asserted as fact above:
- The `L1/L2/L3` escalation ladder is a presented default, not a claim that it matches any specific organization's actual on-call structure — always overwrite with real contacts.
- The `10-15 minutes` metric observation window in the Deployment Checklist is a placeholder heuristic from the source member, not a measured optimum.

One correction made during consolidation: the source member's "Core Capabilities" advertised only deployment and incident templates, while its own reference file ships four (adding Database Maintenance and Staleness Detection). The merged version lists all four so the assets are actually discoverable.
