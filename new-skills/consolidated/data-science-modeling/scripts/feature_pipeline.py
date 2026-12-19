#!/usr/bin/env python3
"""
Feature engineering pipeline for structured tabular data.

Ported from the inline code in the source skill (senior-data-scientist/SKILL.md,
"Core Workflow 2"), with one substantive correction:

The original checklist asserted "Generate lag/rolling features BEFORE the
train/test split to avoid leakage." The stated reasoning is inverted, and
following it literally introduces leakage. The correct rule, implemented here,
splits feature-derived from target-derived transforms:

  * FEATURE-derived lags/rollings (of input columns) may be computed on the
    full chronologically sorted frame, because doing so after the split would
    inject NaNs at fold boundaries and destroy continuity. This is safe as
    long as the split itself respects time order.
  * TARGET-derived features (target encoding, rolling target means) MUST be
    fitted inside each CV fold on training data only. Computing these before
    the split is a textbook leak.

Requires: pandas, numpy, scikit-learn>=1.2 (OneHotEncoder(sparse_output=...))
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


def build_feature_pipeline(
    numeric_cols: list,
    categorical_cols: list,
    date_cols: list | None = None,
) -> ColumnTransformer:
    """
    A fitted-ready ColumnTransformer. Fit on TRAIN only, then transform test.

    remainder="drop" is deliberate: silent inclusion of unexpected columns is
    a common production failure, so new columns must be added explicitly.
    """
    numeric_pipeline = Pipeline([
        ("impute", SimpleImputer(strategy="median")),
        ("scale", StandardScaler()),
    ])
    categorical_pipeline = Pipeline([
        ("impute", SimpleImputer(strategy="most_frequent")),
        ("encode", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
    ])
    transformers = [
        ("num", numeric_pipeline, numeric_cols),
        ("cat", categorical_pipeline, categorical_cols),
    ]
    return ColumnTransformer(transformers, remainder="drop")


def add_time_features(df: pd.DataFrame, date_col: str) -> pd.DataFrame:
    """Cyclical day-of-week / month encodings plus an weekend indicator."""
    df = df.copy()
    df[date_col] = pd.to_datetime(df[date_col])
    df["dow_sin"] = np.sin(2 * np.pi * df[date_col].dt.dayofweek / 7)
    df["dow_cos"] = np.cos(2 * np.pi * df[date_col].dt.dayofweek / 7)
    df["month_sin"] = np.sin(2 * np.pi * df[date_col].dt.month / 12)
    df["month_cos"] = np.cos(2 * np.pi * df[date_col].dt.month / 12)
    df["is_weekend"] = (df[date_col].dt.dayofweek >= 5).astype(int)
    return df


def add_lag_features(
    df: pd.DataFrame,
    group_col: str,
    value_col: str,
    lags=(1, 7, 28),
    rolling_windows=(7, 28),
) -> pd.DataFrame:
    """
    Leakage-safe lag/rolling features.

    The frame MUST be sorted chronologically beforehand. Computation is done
    per group (e.g. per user, per product) so that a lag never crosses units.

    Safe to run on the full frame because these are feature-derived, not
    target-derived: they only look BACKWARD within a group. Do not adapt this
    to encode the target column; target encodings must be fitted per CV fold.
    """
    df = df.copy()
    for lag in lags:
        df[f"{value_col}_lag{lag}"] = (
            df.groupby(group_col)[value_col].shift(lag)
        )
    for window in rolling_windows:
        grouped = df.groupby(group_col)[value_col].shift(1)
        df[f"{value_col}_rollmean{window}"] = grouped.rolling(window, min_periods=1).mean()
    return df


FEATURE_CHECKLIST = [
    "Never fit transformers on the full dataset: fit on train, transform test.",
    "Log-transform right-skewed numeric features before scaling.",
    "For high-cardinality categoricals (>50 levels), use target encoding or embeddings, "
    "fitted INSIDE each CV fold, never on the full frame.",
    "Feature-derived lags: safe on the full chronologically sorted frame (see add_lag_features). "
    "Target-derived encodings: fold-local only. The distinction is what prevents leakage.",
    "For time-ordered data, split chronologically, not randomly. Random splits leak the future.",
    "Document each feature's business meaning alongside its code.",
]


if __name__ == "__main__":
    demo = pd.DataFrame({
        "date": pd.date_range("2026-01-01", periods=10),
        "user": ["a", "b"] * 5,
        "spend": range(10),
    })
    out = add_lag_features(demo, "user", "spend", lags=(1,), rolling_windows=(3,))
    print(out[["date", "user", "spend", "spend_lag1", "spend_rollmean3"]].to_string())
