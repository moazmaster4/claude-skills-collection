---
name: data-quality-audit
description: >-
  Audit datasets for completeness, consistency, accuracy, and validity. Use when
  the user says "profile this data", "what's wrong with this dataset", "is this
  data clean", "data quality", "missing values", "outliers", "anomalies",
  "is this data ready for modeling", or asks to set up data-quality monitoring.
  Profiles distributions, detects anomalies and outliers with multiple methods,
  classifies missingness patterns, and produces a scored, prioritized
  remediation plan.
version: 2.3.0
source_members:
  - data-quality-auditor  # /root/.claude/skills/data-quality-auditor — sole member; 3 scripts + reference copied in
domain: engineering
---

# Data Quality Audit

Systematically assess dataset health, surface hidden issues that corrupt
downstream analysis, and prescribe prioritized fixes. Move fast, think in
impact, and never let "good enough" data quietly poison a model or dashboard.

---

## When to use

- A dataset you have never assessed before, from a new source, vendor, or table.
- A specific column, metric, or pipeline stage is suspected of being wrong.
- Recurring quality checks are needed on a live ingestion pipeline.
- A model or dashboard is behaving oddly and raw data is a candidate cause.

**When NOT to use:**
- You need to *design or optimize the database schema* — use the `database-design`
  skill.
- You need to *build the ETL pipeline itself* — that is a data-engineering task,
  not an audit.
- The dataset is a financial-model *output* needing model validation — use a
  financial-analysis skill.

---

## Modes

| Mode | Name | Use when | Origin |
|---|---|---|---|
| **Mode 1** | Full Audit (New Dataset) | Dataset never assessed before | `data-quality-auditor` Mode 1 |
| **Mode 2** | Targeted Scan (Specific Concern) | A specific column / metric / pipeline stage is suspected | `data-quality-auditor` Mode 2 |
| **Mode 3** | Ongoing Monitoring Setup | Recurring checks on a live pipeline | `data-quality-auditor` Mode 3 |

### Mode 1 — Full Audit (New Dataset)

1. **Profile** — run `scripts/data_profiler.py` for shape, types, completeness, distributions.
2. **Missing values** — run `scripts/missing_value_analyzer.py` for volume, pattern, and a
   *heuristic* mechanism hint (see honest caveat below).
3. **Outliers** — run `scripts/outlier_detector.py` (IQR, Z-score, modified Z-score).
4. **Cross-column checks** — inspect referential integrity, duplicate rows, logical constraints.
5. **Score & report** — assign the Data Quality Score (DQS) and produce the remediation plan.

### Mode 2 — Targeted Scan (Specific Concern)

1. Ask: *What broke, when did it start, and what changed upstream?*
2. Run the relevant script against the suspect columns only (`--columns`, `--threshold`).
3. Compare distributions against a known-good baseline if available.
4. Trace issues to root cause (source system, ETL transform, ingestion lag).

### Mode 3 — Ongoing Monitoring Setup

1. Identify the 5–8 critical columns driving key metrics.
2. Define thresholds: acceptable null %, outlier rate, value domain.
3. Generate a monitoring checklist and alerting logic from `data_profiler.py --monitor`.
4. Schedule checks at ingestion cadence.

**⚠ Correction to the `--monitor` output.** The monitor band is generated as
`mean ± 2×std`. Mean and standard deviation are themselves distorted by the
outliers and skew this check exists to catch, so on skewed columns (revenue,
latency, page views) the band is too wide to alert usefully. When defining
alert thresholds from `--monitor` output, replace the σ-band with a robust
baseline: compare against the **median and IQR** of the known-good period, or
use a quantile drift check (e.g. flag when the current period's p95 moves
beyond the baseline p95 envelope). Keep the σ-band only for columns confirmed
to be roughly symmetric. Confidence: **high** — verified by reading
`data_profiler.py` (line ~215) and consistent with the reference's own warning
that mean/std are self-defeating under contamination.

---

## Tools

All three scripts are stdlib-only Python 3 (no pip installs) and read CSV.
Invoked relative to this skill's directory.

### `scripts/data_profiler.py`
Full dataset profile: shape, dtypes, null counts, cardinality, value
distributions, and a Data Quality Score.

- Per-column null %, unique count, top values, min/max/mean/std
- Detects constant columns, high-cardinality text fields, mixed types
- Outputs DQS (0–100) from completeness + consistency signals
- `--monitor` prints a threshold-ready summary for alerting (caveat above)

```bash
python3 scripts/data_profiler.py --file data.csv
python3 scripts/data_profiler.py --file data.csv --columns col1,col2,col3
python3 scripts/data_profiler.py --file data.csv --format json
python3 scripts/data_profiler.py --file data.csv --monitor
```

### `scripts/missing_value_analyzer.py`
Deep-dive into missingness: volume, patterns, and a heuristic mechanism hint.

- Null co-occurrence matrix and pattern classification (random / systematic / correlated)
- Imputation strategy recommendation per column
- Estimates downstream impact if missingness is ignored

```bash
python3 scripts/missing_value_analyzer.py --file data.csv
python3 scripts/missing_value_analyzer.py --file data.csv --threshold 0.05
python3 scripts/missing_value_analyzer.py --file data.csv --format json
```

**Honest caveat on MCAR/MAR/MNAR.** The analyzer's mechanism label is a
heuristic from null *co-occurrence* and positional clustering. MNAR is
fundamentally not identifiable from observed data alone — the missing value
is by definition unobserved, so no statistic can confirm that missingness
depends on it. Treat every label as a hypothesis to test against domain
knowledge, not a finding. When the analyzer returns "Insufficient data" (common
below roughly 20–30 rows of nulls), it has no signal at all. escalate any
MNAR-suspect column to the domain owner before imputing. Confidence: **high** —
verified by reading `classify_mechanism()` in the script, which itself documents
"can't fully detect" for MNAR.

### `scripts/outlier_detector.py`
Multi-method outlier detection with business-impact context.

- IQR (robust, non-parametric) — `Q1 − 1.5×IQR` / `Q3 + 1.5×IQR`
- Z-score (assumes near-normal; threshold default commonly 3.0)
- Modified Z-score (Iglewicz–Hoaglin, robust to skew): `M = 0.6745×|x−median|/MAD`, flag `M > 3.5`
- Per-column outlier count, %, boundary values
- Flags columns where outliers may be errors vs. legitimate extremes

```bash
python3 scripts/outlier_detector.py --file data.csv
python3 scripts/outlier_detector.py --file data.csv --method iqr
python3 scripts/outlier_detector.py --file data.csv --method zscore --threshold 2.5
python3 scripts/outlier_detector.py --file data.csv --format json
```

Method-selection rule (from `references/data-quality-concepts.md`): **IQR** is
the default for business data; **modified Z-score** for skewed distributions;
plain **Z-score** only when the column is approximately normal and contamination
is under ~5%.

---

## Data Quality Score (DQS)

A 0–100 composite across five dimensions. Report it at the top of every audit.

| Dimension | Weight | What it measures |
|---|---|---|
| Completeness | 30% | Null / missing rate across critical columns |
| Consistency | 25% | Type conformance, format uniformity, no mixed types |
| Validity | 20% | Values within expected domain (ranges, categories, regexes) |
| Uniqueness | 15% | Duplicate rows, duplicate keys, redundant columns |
| Timeliness | 10% | Freshness of timestamps, lag from source system |

**Scoring thresholds:**
- 🟢 85–100 — Production-ready
- 🟡 65–84 — Usable with documented caveats
- 🔴 0–64 — Remediation required before use

**⚠ DQS is blind without a declared value domain.** The scorer computes Validity
from internal type/shape signals, not from your business rules. Verified by test:
a column of human ages containing `999` scored Validity 100 and the dataset an
overall 🟢 94/100 while that value is plainly impossible. A high DQS is
necessary, not sufficient — always pair it with the explicit domain checks in
the Proactive Risk Triggers below. Confidence: **high** (reproduced against a
test CSV).

The five dimensions are loosely aligned with ISO 8000-8 / DAMA-DMBOK concepts,
but **the specific weights are this skill's choice, not a standard's
prescription** — do not cite the weights as an industry standard.

---

## Proactive Risk Triggers

Surface these unprompted whenever you spot the signals:

- **Silent nulls** — nulls encoded as `0`, `""`, `"N/A"`, `"null"` strings, or
  legacy sentinels (`-1`, `9999`). Completeness metrics lie until these are caught.
- **Leaky timestamps** — future dates, dates before system launch, timezone-naive
  datetimes that silently shift comparisons by hours.
- **Cardinality explosions** — free-text fields with thousands of unique values
  masquerading as categorical. Breaks one-hot encoding silently.
- **Duplicate keys** — PKs that are not unique invalidate joins and aggregations.
- **Distribution shift** — current distribution diverges from baseline. Prefer a
  robust quantile/median-IQR comparison over a mean±2σ rule (see Mode 3 caveat).
- **Correlated missingness** — nulls concentrated in a specific time range, user
  segment, or region: evidence of a systematic gap, not random dropout.
- **Dirty-string variants** — trailing/leading whitespace (`"active "` ≠
  `"active"`), encoding mismatches (UTF-8 vs Latin-1), and numbers stored in
  scientific-notation strings. These cause silent join failures.

---

## Remediation Playbook

### Missing values
| Null % | Recommended action |
|---|---|
| < 1% | Drop rows (if dataset is large) or impute with median/mode |
| 1–10% | Impute; add a binary indicator column `col_was_null` |
| 10–30% | Impute cautiously; investigate root cause; document assumption |
| > 30% | Flag for domain review; do not impute blindly; consider dropping column |
| > 50% with no business justification | Drop the column — it carries little signal |

**Golden rule:** whenever you impute at >1% nulls, add a `col_was_null` indicator.
The fact of missingness is often itself predictive and imputation erases it.

MNAR-suspect columns: **do not impute.** Escalate to the domain owner; imputing
MNAR injects systematic bias (e.g. high earners skipping the income field).

### Outliers
- **Likely data error** (physically impossible value): cap, correct, or drop.
- **Legitimate extreme** (valid but rare): keep, document, consider log transform for modeling.
- **Unknown** (cannot decide without domain input): flag, do not silently remove.

### Duplicates
1. Confirm the uniqueness key with the data owner before deduplicating.
2. Prefer `keep='last'` for event data (most recent state wins).
3. Prefer `keep='first'` for slowly-changing-dimension tables.

---

## Quality Loop

Tag every finding with a confidence level:

- 🟢 **Verified** — confirmed by data inspection or domain owner.
- 🟡 **Likely** — strong signal but not fully confirmed.
- 🔴 **Assumed** — inferred from patterns; needs domain validation.

Never auto-remediate 🔴 findings without human confirmation.

---

## Output Artifacts

| Request | Deliverable |
|---|---|
| "Profile this dataset" | Full DQS report with per-column breakdown and top issues ranked by impact |
| "What's wrong with column X?" | Targeted column audit: nulls, outliers, type issues, domain violations |
| "Is this data ready for modeling?" | Model-readiness checklist with pass/fail per ML requirement |
| "Help me clean this data" | Prioritized remediation plan with specific transforms per issue |
| "Set up monitoring" | Threshold config + alerting checklist for critical columns |
| "Compare this to last month" | Distribution comparison report with drift flags |

### Communication standard
Structure all audit reports as:

**Bottom Line** — DQS score and one-sentence verdict (e.g. "DQS: 61/100 — remediation required before production use").
**What** — the specific issues found, ranked by severity × breadth.
**Why It Matters** — business or analytical impact of each issue.
**How to Act** — specific, ordered remediation steps.

---

## Conflict Resolutions

Single-member family, so no inter-member conflicts. Three internal
inconsistencies were found and resolved explicitly:

1. **Missing-value thresholds differ between SKILL and reference.** The playbook
   ended at "> 30%", the reference at "> 50%". Resolution: both are kept and
   ordered — >30% escalates to domain review, >50% with no justification is the
   drop threshold. Not contradictory; they are two rungs of the same ladder.
   Confidence: **high**.
2. **Indicator-column rule.** Playbook implies the indicator at 1–10%, the
   reference's golden rule says ">1%". Resolution: follow the stricter golden
   rule (>1% → add `col_was_null`) since it is the more conservative and more
   defensible claim. Confidence: **high**.
3. **σ-based drift detection vs. the reference's own warning against σ-based
   methods.** Resolved in Mode 3 above: prefer robust median/IQR baselines for
   skewed columns. Confidence: **high**.

---

## Confidence & Unverified Claims

- **High** — the three scripts were executed against a test CSV and produce
  working text and JSON output; the DQS weights, thresholds, and remediation
  tables are internally consistent; MCAR/MAR/MNAR and outlier formulas
  (Rubin 1976; Iglewicz & Hoaglin 1993) match standard references in
  `references/data-quality-concepts.md`.
- **Medium** — the DQS-to-ISO-8000/DAMA "alignment" is conceptual, not
  normative. The weights are the author's. Do not present the score as a
  certified metric.
- **Low** — no external verification of the *practical* accuracy of the
  heuristic mechanism classifier or the DQS thresholds against real production
  data. Both are reasonable defaults, unvalidated at scale.
- **Not verified** — the bibliography in the reference file (Rubin 1976
  *Biometrika*; Iglewicz & Hoaglin 1993; DAMA-DMBOK 2nd ed.; ISO 8000-8) was
  not re-checked against the sources in this consolidation; the citations are
  long-standard and very likely correct, but treat as unverified.

## References

- `references/data-quality-concepts.md` — MCAR/MAR/MNAR theory, DQS methodology,
  outlier detection methods, imputation strategies, silent-failure catalog.
