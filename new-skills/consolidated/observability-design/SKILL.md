---
name: observability-design
description: >-
  Design production observability strategies — SLI/SLO frameworks, error budgets,
  multi-window burn-rate alerts, alert-noise optimization, and role-based dashboards.
  Use when asked to define SLIs/SLOs/SLAs, calculate error budgets, fix alert fatigue
  or noisy alerts, find monitoring coverage gaps, design or generate Grafana dashboards,
  apply golden signals / RED / USE methods, set reliability targets by service
  criticality, or build runbooks and escalation policy for monitoring.
version: 2.0.0
metadata:
  domain: engineering
  source_members:
    - observability-designer
  consolidates: SKILL.md, README.md, scripts/, assets/, references/, expected_outputs/
  bundled_scripts:
    - scripts/slo_designer.py
    - scripts/alert_optimizer.py
    - scripts/dashboard_generator.py
  references:
    - references/slo_cookbook.md
    - references/alert_design_patterns.md
    - references/dashboard_best_practices.md
---

# Observability Design

Design production-ready observability: SLI/SLO frameworks with error budgets and
multi-window burn-rate alerting, alert-noise optimization, and role-based dashboards.
Combines the three pillars (metrics, logs, traces) with the golden-signals, RED and
USE frameworks. Everything here is runnable offline with Python 3.7+ and the standard
library only — no external dependencies.

## When to use

Invoke this skill when the task involves any of:

- **SLO design** — "define SLIs/SLOs for service X", "what availability target should
  this service have", "how much downtime does 99.9% allow", "calculate our error budget".
- **Alert quality** — "we get too many pages", "alerts are noisy", "find false-positive
  alerts", "which alerts are duplicates", "our alerts have no runbooks", "alert fatigue".
- **Coverage gaps** — "are we monitoring everything we should", "which golden signals
  are missing for this service".
- **Dashboards** — "build a dashboard for service X", "what panels does an SRE need",
  "generate Grafana JSON", "our dashboards are unreadable during incidents".
- **Reliability program** — "start an SLO program", "error budget policy", "SLA with
  penalties", "burn-rate alerting", "MTTD/MTTR improvement".

Do not use for: incident response in progress (use incident-commander skills), log
parsing at scale, or ML model training pipelines — this skill only *designs* the
observability for such systems.

## Modes / frameworks

All modes originate from the single source member `observability-designer`. They are
genuinely different methods for the same job (generate vs. audit vs. visualize) and are
kept as separate entry points.

### Mode 1 — SLO Framework Design (`scripts/slo_designer.py`)

Generates a complete SLI/SLO framework from a service description: SLI definitions with
PromQL, criticality-based targets, error budgets per time window, multi-window burn-rate
alerts, SLA recommendations with penalty tiers, monitoring-tool recommendations, and a
step-by-step implementation guide with effort estimates.

```bash
# From a service definition file
python3 scripts/slo_designer.py --input assets/sample_service_api.json --output slo.json

# From CLI parameters
python3 scripts/slo_designer.py --service-type api --criticality critical \
    --user-facing true --service-name payment-service --output slo.json

# Summary only, no JSON written
python3 scripts/slo_designer.py --input assets/sample_service_web.json --summary-only
```

Supported service types: `api`, `web`, `database`, `queue`, `batch`, `ml` (all six
produce non-empty frameworks). Criticality levels and their default targets:

| Criticality | Availability | P95 latency | P99 latency | Error rate |
|-------------|--------------|-------------|-------------|------------|
| critical    | 99.99%       | 100 ms      | 500 ms      | 0.1%       |
| high        | 99.9%        | 200 ms      | 1000 ms     | 0.5%       |
| medium      | 99.5%        | 500 ms      | 2000 ms     | 1%         |
| low         | 99%          | 1000 ms     | 5000 ms     | 2%         |

Override any target by adding `custom_slos` to the service definition:

```json
{
  "name": "special-service", "type": "api", "criticality": "high", "user_facing": true,
  "custom_slos": {
    "availability_target": 0.9995,
    "latency_p95_target_ms": 150,
    "latency_p99_target_ms": 800,
    "error_rate_target": 0.002
  }
}
```

The output records which target source was used under `metadata.slo_target_source`.

### Mode 2 — Alert Optimization (`scripts/alert_optimizer.py`)

Audits an existing alert configuration and produces an optimized version. Detects noisy
alerts (scored), coverage gaps against golden signals and monitoring categories,
duplicate/semantically-similar alerts, threshold issues, and alert-fatigue risk; then
generates an improved config plus an HTML or JSON report.

```bash
python3 scripts/alert_optimizer.py --input assets/sample_alerts.json --analyze-only
python3 scripts/alert_optimizer.py --input assets/sample_alerts.json --output optimized.json
python3 scripts/alert_optimizer.py --input assets/sample_alerts.json --report report.html --format html
```

Feed richer input for better analysis — each alert may carry `historical_data`
(`fires_per_day`, `false_positive_rate`), which the analyzer weights more heavily than
regex heuristics. Analysis categories: availability, latency, error_rate,
resource_utilization, security, business_metrics.

### Mode 3 — Dashboard Generation (`scripts/dashboard_generator.py`)

Produces a dashboard specification or importable Grafana JSON, plus optional markdown
documentation, with role-optimized layouts and service-type-specific panels.

```bash
python3 scripts/dashboard_generator.py --input assets/sample_service_web.json --output dashboard.json
python3 scripts/dashboard_generator.py --service-type api --name "Payment Service" --role developer --output dev.json
python3 scripts/dashboard_generator.py --input assets/sample_service_api.json --format grafana --output grafana.json --doc-output docs.md
```

Roles and their focus: `sre` (availability, latency, errors, resources, 30s refresh),
`developer` (latency, errors, throughput, business metrics, 1m), `executive`
(availability, business metrics, user experience, 5m), `ops` (resources, capacity,
alerts, deployments, 15s).

### Reference frameworks (knowledge layer)

These three reference docs from the source member carry the reasoning behind the scripts;
read them when the generated output needs to be judged or hand-edited:

- `references/slo_cookbook.md` — SLI selection criteria and anti-patterns, target-setting
  strategies (historical performance, user-journey mapping, error-budget approach), error
  budget policies (conservative/balanced/aggressive), the SLO implementation ladder
  (levels 1-3), dependency-SLO math, batch freshness/throughput/quality SLOs, and the
  monthly/quarterly SLO review process.
- `references/alert_design_patterns.md` — the four golden rules of alerting, six design
  patterns (symptoms-not-causes, multi-window, burn rate, hysteresis, composite,
  contextual), routing/escalation patterns, fatigue prevention (grouping, suppression,
  throttling), runbook template, alert quality metrics (precision, MTTR, fatigue
  indicators), and five anti-patterns.
- `references/dashboard_best_practices.md` — information hierarchy (top/middle/bottom
  thirds), the 7±2 rule, color psychology and color-blind palettes, four dashboard
  archetypes (overview, SRE operational, developer debug), F-pattern and Z-pattern
  layouts, panel design examples, time-range strategy by dashboard type, template
  variables and drill-downs, recording rules for query performance, and the dashboard
  lifecycle (create/maintain/retire).

## Conflict resolutions (decision rules)

The source member contains internal disagreements. These are the resolutions — apply
them whenever a generated artifact or a user question touches the disputed point.

1. **Burn-rate alert severity.** The script originally derived severity from *budget
   consumed percent* (2%→critical, 5%→warning, >5%→info), which made the slow-burn
   "10% of budget in 3 days" alert `info`. `references/alert_design_patterns.md` and
   `references/slo_cookbook.md` both assign fast burn = critical (page) and slow burn =
   warning (ticket). **Resolution: severity follows the burn-rate multiplier** —
   burn rate ≥ 6x → critical, > 1x → warning, otherwise info — matching the page/ticket
   split in the Google SRE practice the references describe. Fixed in the script;
   high confidence.

2. **"`for` clause" vs. hysteresis.** The alert optimizer labelled a missing `for`
   clause as "No hysteresis". They are different mechanisms: a `for` clause requires a
   condition to *persist* before firing; hysteresis uses *different thresholds* for
   firing and resolving (`references/alert_design_patterns.md` Pattern 4).
   **Resolution: treat them as separate checks.** A `for` clause is the minimum gate;
   add hysteresis only when an alert flaps around its threshold. The false-positive bug
   that flagged alerts *having* a `for` clause as missing one is fixed; high confidence.

3. **Error Rate SLI measured the wrong thing.** The Error Rate SLI was defined as
   non-5xx ÷ total — byte-identical to the Availability SLI, so the framework emitted
   two SLIs measuring success rate. **Resolution: Error Rate is now bad-events ÷ total**
   (`code=~"5.."`), with Availability unchanged as good-events ÷ total. Availability
   remains the SLI that carries burn-rate alerts, which is standard; high confidence.

4. **SLO-derived thresholds vs. the "sensitive threshold" noise heuristic.** The alert
   optimizer flags `error rate > 0.0xx` as a "very low error rate threshold", and the
   SLO designer's fast-burn threshold for a critical service is 14.4 × 0.001 = 0.0144 —
   so script A's output would be flagged noisy by script B. **Resolution: SLO-derived
   burn-rate and error-budget thresholds are exempt from the noise heuristic.** Run Mode 1
   first; when running Mode 2, ignore "very low error rate threshold" findings on alerts
   whose expression came from a burn-rate/error-budget framework. The heuristic targets
   *static, hand-picked* thresholds with no SLO rationale; medium confidence (the heuristic
   itself is regex-based and coarse — see Limitations).

5. **Panel count: 7±2 vs. 20-30.** `SKILL.md` said "maximum 7±2 panels per dashboard
   screen" while `references/dashboard_best_practices.md` says 20-30 panels per dashboard
   and `max_panels_per_dashboard: 25`. **Resolution: both are true at different levels.**
   5-9 panels per *screen view / section row* (cognitive load); up to ~25 panels per
   dashboard when organized into collapsed sections. The dashboard generator emits 14
   panels across 4 sections (3-4 per section), which satisfies the per-screen rule on
   both readings; high confidence.

6. **SLO target tables differ.** The README's criticality table gives point values
   (critical = 99.99%, 100 ms P95, 0.1%) while `slo_cookbook.md` gives ranges (critical
   = 99.95-99.99%, 100-200 ms P95, <0.1%). **Resolution: point values are the starting
   default, ranges are the validation envelope.** Generate with the defaults, then verify
   the target falls inside the cookbook range and is justified by 4-6 weeks of historical
   data; adjust via `custom_slos`. Never ship a 99.99% target where 99.9% would do —
   cost is exponential (cookbook Mistake 3); high confidence.

7. **Severity taxonomy: 3 levels vs. 4.** `references/alert_design_patterns.md` and the
   dashboard generator use critical/warning/info; `alert_optimizer.py` also knows a
   `high` severity in `SEVERITY_PRIORITY`. **Resolution: canonical levels are
   critical/warning/info.** Treat `high` as a legacy alias folded into `warning**;
   low confidence (no doc states this explicitly — it is the only reading that keeps the
   fatigue-ratio math, which adds `high` into the warning bucket, self-consistent).

8. **"Alert on symptoms, not causes" vs. resource-utilization coverage.** The alert
   optimizer reports `resource_utilization` and `security` as *coverage categories*,
   which can look like it contradicting "don't alert on CPU". **Resolution: coverage ≠
   alerting.** A coverage gap in resource_utilization means the metric is not *visible*,
   not that it must *page*. Add it to dashboards; only convert it to an alert when a
   user-facing symptom is provably tied to it; high confidence.

9. **Error-budget policy thresholds are not in the script output.** The script computes
   budgets and burn-rate alerts but emits no budget *policy* (what happens at 50%/75%/90%
   consumed). **Resolution: the policy layer comes from `references/slo_cookbook.md`**
   (conservative / balanced / aggressive tiers). Attach the appropriate tier by
   criticality when handing off the framework; high confidence.

## Step-by-step procedure

Follow this order for a greenfield observability build; jump to the matching mode for an
audit-only request.

1. **Describe the service.** Capture `name`, `type`, `criticality`, `user_facing`,
   `team`, `environment`, `dependencies`. Use `assets/sample_service_api.json` (critical
   API) and `assets/sample_service_web.json` (high-priority web app) as templates.
2. **Generate the SLO framework** (Mode 1). Read the summary; confirm the SLI list
   matches how users experience the service. Reject any SLI that fails the cookbook's
   four criteria (measurable, meaningful, controllable, proportional).
3. **Validate targets.** Compare generated targets against the criticality table and the
   cookbook's ranges. If 4-6 weeks of historical data exist, prefer the
   historical-performance method and override with `custom_slos`. Check dependency math:
   `SLO_service ≤ min(SLO_inherent, ∏ SLO_dependencies)` — a service on three 99.9%
   dependencies cannot credibly claim 99.99%.
4. **Choose the error-budget policy tier** (cookbook: conservative for critical,
   balanced for standard, aggressive for early-stage) and add it to the handoff. Note
   that the script output does not include it (see conflict 9).
5. **Instrument.** The framework's `implementation_guide` lists prerequisites and six
   steps with effort estimates (roughly 1-2 weeks total). Emit recording rules for every
   SLI before writing dashboard queries — the cookbook's query-performance section
   requires it.
6. **Generate dashboards** (Mode 3). Produce one per persona (SRE operational +
   developer debug at minimum; executive overview for stakeholder services). Verify the
   golden-signals section is present, drill-down paths resolve, and panel count per
   screen view stays within 7±2.
7. **Audit the alert config** (Mode 2) once alerting exists. Triage by noise score, then
   coverage gaps, then duplicates. Populate `historical_data` from your monitoring API
   before re-running — false-positive rate is the single highest-weighted signal.
8. **Write runbooks.** Every alert that survives optimization gets a runbook using the
   template in `references/alert_design_patterns.md` (immediate actions, investigation
   steps, resolution actions, escalation). No alert ships without one.
9. **Test.** Validate alert rules against historical data; run chaos-style checks that
   alerts fire under controlled failure and resolve when conditions clear.
10. **Establish the review cadence.** Monthly SLO review (achievement, budget analysis,
    incident correlation, SLI quality, target adjustment) and quarterly health check
    (user impact validation, business alignment, measurement quality, cost/benefit).
11. **Track success metrics.** MTTD, MTTR, alert precision (true positives ÷ all firings),
    SLO achievement rate, and observability cost as a percentage of infrastructure spend.

## Output format

- **SLO framework** — JSON: `metadata`, `slis[]` (each with PromQL good/bad/total events
  or a threshold query), `slos[]` (target, operator, time windows), `error_budgets[]`
  (rate, per-window amounts, burn-rate alerts with window-substituted PromQL
  conditions), `sla_recommendations`, `monitoring_recommendations`, `implementation_guide`.
  See `expected_outputs/sample_slo_framework.json`.
- **Alert analysis / optimized config** — JSON, or HTML via `--report ... --format html`.
  Sections: noise findings with scores and reasons, coverage gaps, duplicate groups,
  threshold issues, fatigue risk, prioritized recommendations. See
  `expected_outputs/optimized_alerts.json`.
- **Dashboard** — JSON spec (sections, panels, template variables, drill-downs, alert
  integration) or Grafana-importable JSON (`--format grafana`), plus optional markdown
  documentation (`--doc-output`). See `expected_outputs/sample_dashboard.json`.

When presenting results to a user, lead with the 3-5 highest-impact findings (coverage
gaps, noisiest alerts, tightest SLO targets) rather than the full JSON.

## Fixes applied in this consolidation

The source member's scripts were read, executed, and defect-tested. These verified bugs
were fixed in the copies bundled here (the originals under `/root/.claude/skills` are
untouched):

- `slo_designer.py` — Availability SLI query was invalid PromQL (`rate()` with no range
  selector); now uses `[5m]`.
- `slo_designer.py` — Error Rate SLI duplicated the Availability SLI (both measured
  non-5xx ÷ total); now measures 5xx ÷ total via `bad_events`.
- `slo_designer.py` — Burn-rate alert conditions were pseudo-code (`query_short`,
  threshold compared a raw burn-rate multiplier against an error fraction); now emit
  window-substituted PromQL with `burn_rate × error_budget_rate` as the threshold.
- `slo_designer.py` — Slow-burn alerts were graded `info`; severity now follows the
  burn-rate multiplier per conflict 1.
- `slo_designer.py` — `batch` and `ml` service types were advertised but produced **zero**
  SLIs/SLOs, and `queue`/`database` were incomplete; all SLI definitions are now
  implemented for all six types.
- `slo_designer.py` — `custom_slos` was documented in the README but implemented nowhere;
  now honored, with the source recorded in `metadata.slo_target_source`.
- `alert_optimizer.py` — Threshold analysis flagged alerts as lacking a `for` clause even
  when they had one (`'for:' not in str(alert)` can never match a dict repr containing
  `'for': '5m'`); now checks the `for` key directly, and the finding is labelled correctly
  as a sustained-condition gate rather than hysteresis.
- `expected_outputs/optimized_alerts.json` was documented but missing; it is now
  generated and present, and the other two expected outputs were regenerated against the
  fixed scripts.

## Limitations

- The alert optimizer's noise and "sensitive threshold" detectors are **regex
  heuristics**. They require a literal `%` in several patterns, which Prometheus rules
  never contain, so those patterns match only loosely-similar text. Two patterns also
  overlap so that CPU thresholds from 40% to 90% are all flagged. Treat these findings as
  a triage list, not a verdict — always corroborate with `historical_data`, which the
  analyzer weights more heavily (false-positive rate > 30% alone adds 4 points).
- Burn-rate alert expressions assume HTTP-style metrics (`http_requests_total`). For
  non-HTTP services the availability/error branches are placeholders; supply the SLI
  query yourself. Freshness and accuracy SLIs (data freshness, feature freshness, model
  accuracy, queue depth, resource utilization) are intentionally **monitoring-only** and
  get no SLO — there is no defensible generic criticality-based target for them. Set
  those targets from business requirements and add them by hand.
- The SLO designer assumes Prometheus-style metric names and PromQL. Datadog, CloudWatch
  or InfluxDB users must translate the expressions; the structure (good/total events)
  transfers directly.
- ML observability coverage (drift, bias, feature quality) is limited to SLI *naming*;
  there is no drift-detection logic. Use a dedicated ML-monitoring tool for that.
- Service-level SLA penalty tiers are generated text, not legal terms. Have counsel
  review any real SLA.

## Confidence & unverified claims

- **High confidence** — the SLI/SLO/error-budget structure, the burn-rate windows
  (5m/1h, 30m/6h, 2h/1d, 6h/3d with 14.4x/6x/3x/1x multipliers and 2%/5%/10%/10% budget
  consumption), the golden-signals/RED/USE taxonomy, the criticality target table, the
  dashboard archetypes and 7±2/panel-budget rules, and all conflict resolutions marked
  high above. These are internally consistent, match the bundled references, and match
  widely documented industry practice. All three scripts were executed successfully
  against every service type × criticality combination and against all bundled sample
  inputs.
- **Medium confidence** — the exemption rule for SLO-derived thresholds in conflict 4
  (directionally right, but the boundary between "legitimately tight" and "too tight"
  ultimately needs firing history to draw); the effort estimates in the implementation
  guide (1-2 weeks) which assume a mature Prometheus/Grafana stack and no instrumentation
  gaps; and the claim that observability cost should sit at a low single-digit percentage
  of infrastructure spend (a rule of thumb, not a measured benchmark).
- **Low confidence / unverified** — the specific SLA penalty percentages and the
  "0.1% buffer below SLO" SLA rule (business convention, not derived from anything
  measurable here); the `high` severity alias resolution (conflict 7, inferred from the
  fatigue math rather than stated in any doc); the "F-pattern/Z-pattern" and
  "80/20 operational vs exploratory metrics" claims, which the reference files assert
  from eye-tracking studies without citation; and the exact latency targets per
  criticality (100/200/500/1000 ms), which are plausible defaults but should always be
  replaced with data from the actual service. No web search was performed: every claim
  in the bundled material is self-consistent and the single-member family needed no
  external verification.

## Quick reference

```bash
# Full greenfield build for one service
python3 scripts/slo_designer.py --input service.json --output slo.json
python3 scripts/dashboard_generator.py --input service.json --role sre --output sre-dash.json
python3 scripts/dashboard_generator.py --input service.json --role developer --format grafana --output dev-dash.json
python3 scripts/alert_optimizer.py --input alerts.json --analyze-only --report audit.html --format html

# Audit an existing alerting setup only
python3 scripts/alert_optimizer.py --input alerts.json --output optimized.json

# Learn the reasoning behind any generated artifact
less references/slo_cookbook.md references/alert_design_patterns.md references/dashboard_best_practices.md
```
