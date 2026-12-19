---
name: mlops
description: >-
  Production ML engineering: deploy models safely, run MLOps pipelines, and
  integrate LLMs. Covers canary deployment gates, feature stores, drift
  monitoring (PSI + KS with multiple-comparison correction), automated
  retraining triggers, A/B testing for model comparison, RAG pipeline design,
  and LLM integration with retry/fallback/cost controls. Use when asked about
  deploying a model to production, setting up MLOps infrastructure (MLflow,
  Feast, Kubeflow, Kubernetes, Docker), serving model latency/throughput
  tradeoffs, monitoring a model for data or concept drift, building a RAG
  pipeline, choosing a vector database or chunking strategy, or hardening LLM
  API calls with retries, fallbacks, and token/cost budgets. Production and
  operational concerns only — not model research or initial training.
version: 2.0.0
metadata:
  domain: engineering
  source_members:
    - senior-ml-engineer
  consolidates: SKILL.md, references/, scripts/
  bundled_scripts:
    - scripts/drift_check.py
  references:
    - references/mlops_production_patterns.md
    - references/llm_integration_guide.md
    - references/rag_system_architecture.md
  assets:
    - assets/model_serving.Dockerfile
    - assets/model-serving-deployment.yaml
---

# MLOps

Production ML engineering patterns for model deployment, MLOps
infrastructure, drift monitoring, and LLM integration. Consolidated from the
`senior-ml-engineer` skill; internal contradictions found during review are
resolved explicitly in the "Conflict resolutions" section below rather than
papered over.

## When to use

Invoke this skill when the task involves any of:

- **Model deployment** — "deploy this model to production", "package a model
  in Docker", "set up a canary rollout", "which serving runtime do I pick
  (FastAPI / Triton / TorchServe / Ray Serve)".
- **MLOps pipeline** — "set up experiment tracking", "model registry and
  versioning", "feature store with Feast", "automated retraining", "MLflow".
- **Model monitoring** — "is my model drifting?", "set up drift detection",
  "what PSI threshold should I alert on", "KS test on features", "alert
  thresholds for a model service".
- **A/B testing ML** — "compare two model versions in production", "traffic
  splitting for models", "how much traffic for a model A/B test".
- **LLM integration** — "call an LLM from production code", "retry and
  fallback across providers", "token counting and cost tracking", "structured
  output validation", "rate limit handling".
- **RAG systems** — "build a RAG pipeline", "choose a vector database",
  "chunking strategy", "hybrid search / reranking / query expansion".

Do not use for: choosing or training a model architecture from scratch,
hyperparameter research, pure data engineering (use data-pipeline skills), or
Kubernetes cluster administration (use containerization/infra skills).

## Modes / frameworks

All modes originate from the single source member `senior-ml-engineer`. They
solve the same broad job by genuinely different routes, so each is kept as a
named entry point.

### Mode 1 — Canary Deployment Gate

Rollout safety. Ship a new model version to 5% of traffic, hold for one hour
against the SLO gate, then promote or roll back.

Entry point: `assets/model_serving.Dockerfile` +
`assets/model-serving-deployment.yaml`, workflow in
`references/mlops_production_patterns.md`.

### Mode 2 — Model A/B Test

Model comparison. Split traffic deterministically by user hash and run until
the power-calculated sample size is reached, then decide on statistical
significance.

Entry point: `get_variant()` in `references/mlops_production_patterns.md`.

### Mode 3 — Drift Monitoring

Continuous feature/model health. PSI for tabular and binned features, KS for
continuous univariate diagnostics, both with explicit warning/critical bands
and Holm-Bonferroni correction across features.

Entry point: `scripts/drift_check.py` (runnable; numpy required, scipy
optional).

### Mode 4 — Retraining Loop

Trigger-driven retraining: scheduled, performance drop, drift band, or new
data volume — then train, evaluate against the production baseline, register,
and promote through the Mode 1 gate.

Entry point: retraining pipeline + MLflow registry integration in
`references/mlops_production_patterns.md`.

### Mode 5 — LLM Integration

Production LLM calls: provider abstraction, retry with exponential backoff,
fallback to a secondary provider, token counting, structured-output
validation, and config-driven cost tracking.

Entry point: `references/llm_integration_guide.md`.

### Mode 6 — RAG Pipeline

Retrieval-augmented generation: embedding + chunking strategy, vector store
selection, hybrid retrieval, reranking, and query expansion.

Entry point: `references/rag_system_architecture.md`.

## Conflict resolutions

The member's files contradicted themselves in five places. Each resolution
below is the rule this skill now applies.

### 1. Deployment gate vs warning threshold (resolved: gate on CRITICAL)

- **Was:** the deployment workflow gated promotion on "p95 < 100ms", and the
  monitoring table listed p95 > 100ms as merely *warning* (critical was
  200ms). A warning-level state would therefore fail the release.
- **Resolution:** the canary promotion gate uses CRITICAL thresholds
  (p95 < 200ms, error rate < 0.1%). WARNING thresholds page on-call without
  rolling back. Never gate a release on a warning threshold.
- **Confidence: high** — the original was internally inconsistent; this
  makes the two tables agree.

### 2. PSI vs KS for drift (resolved: PSI default, KS for triage)

- **Was:** the alert table keyed on PSI > 0.2 while the shipped code computed
  a KS p-value at 0.05, with no rule for when to use which.
- **Resolution:** **PSI is the default** for production feature monitoring —
  scale-free, works on binned/categorical features, and stable at large `n`.
  **Use KS when** triaging a specific continuous feature during an incident.
  For KS, report the KS *statistic* as the effect size and apply
  Holm-Bonferroni correction across features: at p < 0.05 with 30 features
  the family-wise false-positive rate is ~79%, so uncorrected multi-feature
  p-values are not a usable alert.
- **Confidence: high** — both metrics are standard; the failure mode of
  uncorrected p-values is well established.

### 3. Canary vs A/B (resolved: both kept, different jobs)

- **Was:** 5% canary in the deployment workflow and 50/50 hash split in the
  A/B section, with no statement of how they differ.
- **Resolution:** not a contradiction — two different questions. Canary asks
  "does the new version break anything?" (SLO gate, fixed 1-hour hold).
  A/B asks "is the new version *better*?" (significance test, run until
  sample size reached). Use canary for every release; use A/B only when you
  have a hypothesis and a success metric with adequate traffic.
- **Confidence: high.**

### 4. Three threshold tables (resolved: one alert contract)

- **Was:** monitoring dimensions table, alert thresholds table, and
  retraining triggers table each carried overlapping, partly conflicting
  numbers (model drift had a 5% level with no warning level; throughput had
  no critical level).
- **Resolution:** one canonical table — see "Alert contract" below.
- **Confidence: high.**

### 5. Hybrid retrieval scoring (resolved: RRF default)

- **Was:** hybrid search added a bounded cosine score to an unbounded raw
  BM25 score, so whichever retriever had the wider score range dominated the
  ranking regardless of `alpha`.
- **Resolution:** use reciprocal rank fusion (scale-free, no `alpha` tuning)
  by default. Keep the weighted sum only with normalized scores
  (min-max per retriever).
- **Confidence: high.**

## Alert contract

The single source of truth for thresholds. Tune to your own SLOs, but keep
the warning/critical separation described in resolution 1.

| Dimension | Metrics | Warning | Critical |
|-----------|---------|---------|----------|
| Latency | p50, p95, p99 | p95 > 100ms | p95 > 200ms |
| Throughput | requests/sec | < 80% baseline | < 50% baseline |
| Errors | error rate, 5xx | > 0.1% | > 1% |
| Data drift (tabular) | PSI | PSI > 0.10 | PSI > 0.20 |
| Data drift (continuous) | KS statistic + adjusted p | adjusted p < 0.05 | KS statistic > 0.10 |
| Model drift | accuracy / AUC decay | > 2% relative drop | > 5% relative drop |

PSI bands: < 0.10 none, 0.10–0.20 moderate (investigate), > 0.20 significant
(evaluate, then retrain).

## Step-by-step procedure

Follow in this order when standing up a new model service.

1. **Export** the trained model to a standardized format (ONNX, TorchScript,
   SavedModel).
2. **Package** with `assets/model_serving.Dockerfile`; pin `requirements.txt`.
3. **Deploy to staging** and run integration tests against it.
4. **Instrument monitoring** before production exposure:
   - latency p50/p95/p99, error rate, throughput;
   - baseline drift report from the reference period via
     `scripts/drift_check.py`.
5. **Canary** at 5% production traffic for 1 hour.
6. **Promote** if CRITICAL thresholds hold; otherwise roll back. Do not gate
   on warning thresholds.
7. **Register** the promoted model in the model registry with version
   metadata and the metrics you compared against the baseline.
8. **Wire the retraining loop**: schedule, performance drop, drift critical
   band, and new-data-volume triggers; each candidate re-enters at step 1.
9. **For LLM workloads**, add the provider abstraction + retry + fallback +
   cost tracking from Mode 5 before the first production call.

## Output format

- **Drift reports** — JSON from `scripts/drift_check.py`: per-feature PSI,
  PSI band, KS statistic and adjusted p-value, severity, plus a top-level
  `summary` with `verdict` (`ok` / `warning` / `critical` / `unknown`),
  the offending feature lists, and a `recommended_action`. Exit code 2 when
  the verdict is critical, so it drops straight into a CI/CD gate.
- **Deployment artifacts** — Dockerfile + Kubernetes manifests, with the
  health/readiness path and port matching.
- **Model A/B results** — primary metric with confidence interval and p-value
  against the pre-registered minimum sample size, plus guardrail metrics.

## Bundled scripts

### Drift check

```bash
python3 scripts/drift_check.py \
    --reference reference.csv \
    --current current.csv \
    --features purchase_count_30d avg_order_value days_since_last_purchase \
    --format csv

# Non-zero exit on critical drift, for use as a pipeline gate
python3 scripts/drift_check.py --reference ref.parquet --current cur.parquet \
    --features f1 f2 --output report.json
```

Implements PSI (quantile bins derived from the reference period only) and the
two-sample KS test with Holm-Bonferroni correction. numpy required; scipy
optional (KS is skipped when absent). Reads parquet or CSV; missing columns
are reported as errors rather than silently skipped.

### Templates

- `assets/model_serving.Dockerfile` — model serving container.
- `assets/model-serving-deployment.yaml` — Kubernetes Deployment + Service
  with readiness probe matching the container health check.

## Tech stack

| Category | Tools |
|----------|-------|
| ML Frameworks | PyTorch, TensorFlow, Scikit-learn, XGBoost |
| LLM Frameworks | LangChain, LlamaIndex, DSPy |
| MLOps | MLflow, Weights & Biases, Kubeflow |
| Data | Spark, Airflow, dbt, Kafka |
| Deployment | Docker, Kubernetes, Triton |
| Databases | PostgreSQL, BigQuery, Pinecone, Redis |

## Confidence & unverified claims

Claims in this skill, ranked:

- **High** — the alert contract, the canary-vs-A/B separation, PSI as the
  default drift metric with KS for triage, Holm-Bonferroni for multi-feature
  testing, RRF over raw-score mixing, and the deployment-gate fix. All
  standard practice, and internally consistent after the resolutions above.
- **Medium** — the Feast `Feature` -> `Field` migration note. `Feature` was
  deprecated in favor of `Field` in Feast 0.20+, but the exact boundary and
  whether `features=[...]` still emits a warning depends on your pinned
  version. Confirm against the Feast docs for the version in your repo. The
  `ValueType` import fix itself is unambiguously correct (the original would
  have raised `NameError` at import).
- **Medium** — the Pinecone v3 client rewrite. `pinecone.init()` was removed
  in pinecone-client 3.0, but index-creation semantics (pod vs serverless)
  differ and were not verified against live API docs.
- **Low / explicitly deprecated** — all LLM list prices and context-window
  figures in `references/llm_integration_guide.md`, and the embedding-model
  table in `references/rag_system_architecture.md`. They are 2024-era
  snapshots retained only for order-of-magnitude reasoning. Production code
  must read prices and context limits from configuration, and fail loudly on
  an unknown model rather than falling back to a default price — the
  original's silent $0.01/$0.03 fallback would have produced unexplainable
  invoices.

### What was dropped and why

- **The three bundled scripts from the source member** —
  `model_deployment_pipeline.py`, `rag_system_builder.py`, and
  `ml_monitoring_suite.py` were byte-identical boilerplate stubs: every one
  was an empty `_execute()` returning `{'success': True}` behind
  `--input`/`--output` arguments. The source SKILL.md claimed they accepted
  `--model model.pkl --target staging`, `--config rag_config.yaml --analyze`,
  and `--config monitoring.yaml --deploy` — none of which existed, so the
  documented invocations would have failed with an argparse error. They were
  advertising, not tooling. Replaced with one genuinely working script,
  `scripts/drift_check.py`, plus the two asset templates; the deployment and
  RAG workflows are prose + inline code in the references, which is what the
  stubs were standing in for.
- **The duplicated, partly-conflicting threshold tables** — merged into the
  single "Alert contract".
