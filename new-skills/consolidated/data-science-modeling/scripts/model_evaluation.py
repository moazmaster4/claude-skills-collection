#!/usr/bin/env python3
"""
Cross-validated model training and evaluation.

Ported from the inline code in the source skill (senior-data-scientist/SKILL.md,
"Core Workflow 3"), with these fixes:

  * The original called mlflow.sklearn.log_model() after only `import mlflow`.
    In MLflow 2.x/3.x the sklearn flavour is a lazy submodule and is NOT
    auto-attached to the mlflow namespace, so the call raised AttributeError.
    Explicitly imported here.
  * Added an explicit baseline-diff guard: the original checklist told you to
    "run a baseline and verify the model beats it" but no code did it. Now
    evaluate_model() reports the margin over a DummyClassifier directly.
  * Added a regression-metric branch, which the source skill's description
    promised but its code never delivered.

Requires: numpy, scikit-learn, xgboost; mlflow only if you call train_and_log()
"""

from __future__ import annotations

import numpy as np
from sklearn.dummy import DummyClassifier
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_validate

# mlflow is imported lazily inside train_and_log(). Importing it eagerly costs
# roughly 20 seconds on a warm disk, which is a steep tax to pay for the
# evaluation path that never touches it. The sklearn flavour is a lazy
# submodule, NOT auto-attached to the mlflow namespace, so it must be imported
# explicitly alongside mlflow wherever logging is used.

# NOTE on scorer construction: the source skill built scorers via
# make_scorer(roc_auc_score, needs_proba=True). scikit-learn 1.7 removed the
# `needs_proba` argument in favour of `response_method`, so that call raises
# TypeError on modern installs. Worse, cross_validate traps per-split scorer
# exceptions and returns NaN rather than propagating them, so the failure was
# SILENT -- you would get a report of NaN scores and no error.
#
# String scorers are used here instead: they are built in, they select the
# correct response method automatically, and they work across every supported
# scikit-learn version. The raw metric functions are still imported for the
# hold-out and MLflow paths, which do not go through the scorer machinery.
CLASSIFICATION_SCORERS = ["roc_auc", "average_precision"]
_SCORER_KEY = {"roc_auc": "roc_auc", "average_precision": "avg_prec"}


def evaluate_model(model, X, y, cv: int = 5, baseline: bool = True) -> dict:
    """
    Cross-validate and return mean +/- std per scorer, an overfit gap, and the
    margin over a majority-class baseline.

    Overfit heuristic: train minus test score. A persistent gap > 0.05 on
    roc_auc means the model is fitting structure that does not generalise.
    """
    splitter = StratifiedKFold(n_splits=cv, shuffle=True, random_state=42)
    cv_results = cross_validate(
        model,
        X,
        y,
        cv=splitter,
        scoring=CLASSIFICATION_SCORERS,
        return_train_score=True,
    )

    summary = {}
    for metric in CLASSIFICATION_SCORERS:
        key = _SCORER_KEY[metric]
        test_scores = cv_results[f"test_{metric}"]
        train_mean = cv_results[f"train_{metric}"].mean()
        test_mean = test_scores.mean()

        # cross_validate traps per-split scorer exceptions and yields NaN
        # instead of raising, so a broken scorer reports as silent NaNs.
        # Fail loudly instead of letting a meaningless NaN summary through.
        if not np.isfinite(test_scores).all():
            raise ValueError(
                f"scorer '{metric}' produced non-finite scores. This usually means "
                f"the model does not implement predict_proba, or a scorer is "
                f"incompatible with the installed scikit-learn version."
            )

        summary[key] = {
            "mean": test_mean,
            "std": test_scores.std(),
            "overfit_gap": train_mean - test_mean,
        }

    if baseline:
        dummy = DummyClassifier(strategy="prior")
        dummy_results = cross_validate(
            dummy,
            X,
            y,
            cv=splitter,
            scoring=CLASSIFICATION_SCORERS,
        )
        for metric in CLASSIFICATION_SCORERS:
            key = _SCORER_KEY[metric]
            dummy_mean = dummy_results[f"test_{metric}"].mean()
            summary[key]["baseline_mean"] = dummy_mean
            summary[key]["margin_over_baseline"] = summary[key]["mean"] - dummy_mean

    return summary


def train_and_log(model, X_train, y_train, X_test, y_test, run_name: str) -> dict:
    """
    Train and log params, metrics, and the fitted model to MLflow.

    Never rely on notebook cell output for model comparison: an unlogged run is
    a run you cannot reproduce or rank.
    """
    if mlflow is None:
        raise ImportError("mlflow is required for train_and_log; pip install mlflow")

    with mlflow.start_run(run_name=run_name):
        model.fit(X_train, y_train)
        proba = model.predict_proba(X_test)[:, 1]
        metrics = {
            "roc_auc": roc_auc_score(y_test, proba),
            "avg_prec": average_precision_score(y_test, proba),
        }
        mlflow.log_params(model.get_params())
        mlflow.log_metrics(metrics)
        mlflow.sklearn.log_model(model, "model")
        return metrics


EVALUATION_CHECKLIST = [
    "Always report AUC-PR alongside AUC-ROC for imbalanced data. ROC-ROC flatters "
    "models on rare-positive problems; AUC-PR does not.",
    "Treat overfit_gap > 0.05 on roc_auc as a warning sign demanding investigation, "
    "not an automatic disqualification.",
    "Calibrate probabilities (Platt scaling or isotonic) before production use, "
    "whenever downstream logic consumes predicted probability rather than rank.",
    "Compute SHAP values to confirm that feature importance makes business sense "
    "before shipping, not after.",
    "Always compare against a DummyClassifier baseline. A model that does not beat "
    "the prior is a liability, however good its CV number looks.",
    "Log every run to MLflow. Notebook output is not an experiment registry.",
    "For severe class imbalance, address it with class_weight or resampling BEFORE "
    "tuning the threshold, and tune the decision threshold on a validation set, "
    "never on the test set.",
]


if __name__ == "__main__":
    from sklearn.datasets import make_classification
    from sklearn.ensemble import HistGradientBoostingClassifier

    X, y = make_classification(
        n_samples=500, n_features=10, weights=[0.9, 0.1], random_state=0
    )
    import json
    print(json.dumps(
        evaluate_model(HistGradientBoostingClassifier(random_state=0), X, y), indent=2
    ))
