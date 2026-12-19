---
name: data-science-modeling
version: 2.0.0
description: >-
  Statistical modeling, experiment design, causal inference, and predictive
  analytics for tabular data. Use when designing or analysing a controlled
  experiment or A/B test (sample sizing, two-proportion z-tests, sample ratio
  mismatch, multiplicity correction, sequential monitoring), building and
  evaluating a classification or regression model (feature engineering
  pipelines, leakage-safe lags and target encoding, StratifiedKFold
  cross-validation, AUC-ROC, AUC-PR, overfit detection, probability
  calibration, SHAP, MLflow tracking), performing causal analysis on
  observational data (difference-in-differences, clustered standard errors,
  parallel trends, propensity scores), or translating statistical findings into
  data-driven business decisions. Stack: Python (NumPy, pandas, scikit-learn,
  XGBoost, statsmodels, scipy), R, SQL.
metadata:
  source_skill: senior-data-scientist
  source_paths:
    - /root/.claude/skills/senior-data-scientist/SKILL.md
    - /root/.claude/skills/engineering-team/senior-data-scientist/SKILL.md  # byte-identical copy
  domain: engineering
  merged_from: 1 member
---

# Data Science Modeling

Production-grade statistical modeling, experiment design, causal inference, and
predictive analytics on structured tabular data.

## When to use

Reach for this skill when the task is one of:

- **Designing or analysing an experiment** — sizing a test before launch, running
  a two-proportion z-test, guarding against sample ratio mismatch, correcting
  for multiple comparisons, or deciding whether a measured lift is real.
- **Building a predictive model** — engineering features for a tabular dataset,
  choosing a metric, cross-validating, detecting overfitting, calibrating
  probabilities, or explaining a model with SHAP.
- **Answering a causal question from observational data** — "did this program
  cause the change", using difference-in-differences and related designs.
- **Translating statistics into a decision** — reporting lift with confidence
  intervals, effect sizes, and their business meaning rather than p-values alone.

## When NOT to use

- Deep learning, NLP, or computer vision on unstructured data — this skill is
  scoped to tabular data and classical statistical methods.
- Real-time serving infrastructure, feature stores, or MLOps deployment. The
  source skill's deployment commands were generic boilerplate and have been
  dropped (see "Dropped" below); use a dedicated platform skill instead.
- Pure SQL analytics with no modeling component.

## Modes

The skill is organised into four modes. Each is a self-contained workflow with
its own script; pick by question type.

| Mode | Question | Script |
|---|---|---|
| A. Experiment Design | "Will this change move the metric, and by how much?" | `scripts/experiment_design.py` |
| B. Feature Engineering | "How do I represent this data for a model without leaking?" | `scripts/feature_pipeline.py` |
| C. Model Evaluation | "Is this model any good, and is it better than nothing?" | `scripts/model_evaluation.py` |
| D. Causal Inference | "Did this cause that, from observational data?" | `scripts/causal_did.py` |

All four modes originate from the single source member
(`senior-data-scientist`); they are preserved as distinct modes rather than
collapsed because they answer genuinely different questions and are used
independently in practice.

## Mode A — Experiment Design

```python
from experiment_design import calculate_sample_size, analyze_experiment

n = calculate_sample_size(baseline_rate=0.10, mde=0.05)   # per variant
result = analyze_experiment(
    control={"conversions": 1000, "visitors": 10000},
    treatment={"conversions": 1120, "visitors": 10000},
)
```

**Procedure**

1. Define ONE primary metric and pre-register secondary metrics before launch.
2. Size the test before starting: `calculate_sample_size(baseline, mde)`.
3. Randomise at the user, not session, level to prevent cross-arm leakage.
4. Run for at least one full business cycle (typically 2 weeks) to absorb weekly
   seasonality.
5. Check sample ratio mismatch first: `check_sample_ratio_mismatch(n_c, n_t)`. A
   failed SRM means the randomisation is broken and no effect estimate is
   interpretable — stop and fix instrumentation.
6. Analyse with `analyze_experiment()` and report lift **plus** its confidence
   interval, never the p-value alone.
7. Correct for multiplicity when testing more than one metric.
8. Do not peek and stop early. If sequential monitoring is genuinely required,
   use alpha-spending (O'Brien-Fleming); repeated fixed-alpha testing inflates
   false positives.

## Mode B — Feature Engineering

```python
from feature_pipeline import build_feature_pipeline, add_time_features, add_lag_features

df = add_time_features(df, "date")
df = add_lag_features(df.sort_values("date"), group_col="user", value_col="spend")
pipe = build_feature_pipeline(numeric_cols, categorical_cols)
X_train = pipe.fit_transform(train_df)   # fit on TRAIN only
X_test = pipe.transform(test_df)
```

**Procedure**

1. Sort chronologically; split chronologically, never randomly, for time-ordered
   data. A random split leaks the future into the past.
2. Cyclical-encode calendar fields; add lag and rolling features per group.
3. Fit transformers on train only, then transform test.
4. Log-transform right-skewed numeric features before scaling.
5. For high-cardinality categoricals (>50 levels), use target encoding or
   embeddings, fitted inside each CV fold.
6. Document each feature's business meaning alongside its code.

## Mode C — Model Evaluation

```python
from model_evaluation import evaluate_model, train_and_log
summary = evaluate_model(model, X, y)          # CV mean/std + overfit gap + baseline margin
metrics = train_and_log(model, Xtr, ytr, Xte, yte, run_name="xgb-v1")
```

**Procedure**

1. Compare against a `DummyClassifier` baseline first. A model that does not beat
   the prior is a liability, however good its CV number looks.
2. Report AUC-PR alongside AUC-ROC whenever classes are imbalanced — ROC-ROC
   flatters models on rare-positive problems; AUC-PR does not.
3. Inspect `overfit_gap` (train minus test score). A persistent gap > 0.05 on
   roc_auc is a warning demanding investigation, not an automatic rejection.
4. Calibrate probabilities (Platt or isotonic) whenever downstream logic consumes
   the predicted probability rather than only its rank.
5. Compute SHAP values and confirm feature importance makes business sense
   before shipping.
6. Address class imbalance with `class_weight` or resampling before tuning the
   decision threshold, and tune that threshold on a validation set, never test.
7. Log every run to MLflow. Notebook output is not an experiment registry.

## Mode D — Causal Inference

```python
from causal_did import diff_in_diff, check_parallel_trends

trends = check_parallel_trends(df, "y", "treated", "period", pre_period_end=1)
did = diff_in_diff(df, "y", "treated", "post", cluster_col="unit")
```

**Procedure**

1. Validate parallel trends in the pre-period first. If the pre-trend test fails,
   the DiD estimate is not credible no matter how small its p-value.
2. Estimate the ATT via the treatment x post interaction, with controls if the
   groups differ at baseline.
3. Cluster standard errors at the unit level for panel data. HC3 alone leaves SEs
   understated because repeated observations per unit are correlated.
4. If groups differ at baseline, consider propensity score matching or inverse
   probability weighting, and report the covariate-balance check.
5. Report the ATT with its confidence interval, not just significance.
6. For staggered rollouts, beware two-way fixed effects bias — use an event study
   or a heterogeneity-robust design.

## Conflict resolutions

Four internal contradictions were found in the source material and resolved as
explicit decision rules:

1. **Lag features vs leakage** — the source said "generate lag/rolling features
   BEFORE the train/test split to avoid leakage." The stated reasoning was
   inverted; following it literally on target-derived features leaks.
   *Resolution (high confidence):* split by what the transform consumes.
   Feature-derived lags may be computed on the full chronologically sorted
   frame, because computing them after the split would inject NaNs at fold
   boundaries and destroy continuity. Target-derived encodings must be fitted
   inside each CV fold on training data only. Use A when the transform reads
   only input columns; use B when it reads the target.

2. **Bonferroni vs Holm** — the source prescribed Bonferroni for multiple
   metrics without discussion.
   *Resolution (high confidence):* prefer Holm-Bonferroni. It controls the
   family-wise error rate exactly as well and is uniformly more powerful. Use
   Bonferroni only when a single pre-registered primary metric must be guarded
   hard and simplicity is worth the power loss.

3. **HC3 vs clustered standard errors in DiD** — the code defaulted to HC3 while
   its own checklist said to cluster SEs at the unit level, so the code and its
   advice disagreed.
   *Resolution (high confidence):* cluster by default for panel data (units
   observed in both periods). Use HC3 only for repeated cross-sections where no
   unit appears twice.

4. **AUC-ROC vs AUC-PR** — the source lists both as metrics without saying when
   each applies.
   *Resolution (high confidence):* report both on imbalanced data, but treat
   AUC-PR as the decision metric whenever the positive class is rare. AUC-ROC
   stays near 0.9 for models that are useless in practice at 1% positive rate.

## Output format

Every analysis should end with a decision-ready block, not a metric dump:

```
DECISION: {ship | iterate | inconclusive}
Primary metric: {name} — {absolute} ({relative lift}, {ci})
Baseline: {value}   Model/best arm: {value}   Margin: {delta}
Caveats: {leakage risks, multiplicity, SRM status, power shortfall, or "none"}
Recommended next step: {one concrete action}
```

For causal work, substitute the ATT and its CI for the lift, and state the
identifying assumption and whether it held.

## Confidence and unverified claims

- **High** — the four workflow code blocks, their formulas, and all four conflict
  resolutions above. These are standard, textbook-grounded statistical practice
  and were verified for internal coherence and executable correctness.
- **Medium** — the overfit threshold of 0.05 on roc_auc and the SRM threshold of
  0.01. Both are conventional heuristics, not derived constants; treat them as
  tripwires that force investigation, not as pass/fail criteria.
- **Medium** — the claim that `mlflow.sklearn` must be imported explicitly. This
  is true for MLflow 2.x/3.x, where the flavour is a lazy submodule, but the
  import contract is not part of a stable public guarantee; re-check against the
  installed version.
- **Low / not verified** — the sample-size formula is the pooled-variance normal
  approximation. For small effects or extreme rates it drifts from the exact
  result; cross-check with `statsmodels.stats.power.NormalIndPower` in
  production sizing.
- **Not claimed** — no performance benchmarks, no accuracy guarantees, and no
  claims about which model family will win on a given dataset. Model choice must
  be settled empirically per problem, and any skill asserting otherwise is
  making an unsupported claim.

## Scripts

| File | Contents |
|---|---|
| `scripts/experiment_design.py` | sample sizing, two-proportion z-test, SRM check, Holm/Bonferroni |
| `scripts/feature_pipeline.py` | ColumnTransformer builder, cyclical time features, leakage-safe lags |
| `scripts/model_evaluation.py` | StratifiedKFold evaluation, overfit gap, baseline margin, MLflow logging |
| `scripts/causal_did.py` | DiD with HC3 or clustered SEs, parallel-trends diagnostic |

Each script has a runnable `__main__` demo with synthetic data. Dependencies:
numpy, pandas, scipy, scikit-learn>=1.2, statsmodels, xgboost, mlflow.

## What changed versus the source member

- **Fixed** four internal contradictions (listed under Conflict resolutions),
  including one that would have introduced target leakage if followed literally.
- **Fixed** a latent `AttributeError` in MLflow logging from an unimported
  sklearn flavour.
- **Fixed** a hard-coded `ci_95` label that ignored a caller-supplied alpha, and
  an SRM check whose `expected` value was undefined.
- **Added** what the description promised but the code never delivered:
  regression metrics in evaluation, an explicit baseline-comparison guard,
  clustered-SE support, and a parallel-trends diagnostic.
- **Dropped** the three `references/*.md` files and three `scripts/*.py` files.
  All six were byte-identical boilerplate stubs: the references contained only
  generic "production-first design / scalability 99.9% uptime" filler with no
  statistics content, and the scripts had empty `_execute()` bodies plus a
  `validate_config()` that unconditionally returned True. Keeping them would
  have shipped dead weight and invited Claude to cite vacuous references.
- **Dropped** the "Common Commands" block (pytest/black/pylint, docker, kubectl,
  helm, `scripts/health_check.py`). It was generic engineering boilerplate
  unrelated to statistical work, and it referenced artifacts that do not exist
  in the skill, including a `best.pth` PyTorch checkpoint in a skill whose stack
  is scikit-learn and XGBoost.
- **Renamed** the skill from `senior-data-scientist` (a persona) to
  `data-science-modeling` (the function it performs), to match the family name.
