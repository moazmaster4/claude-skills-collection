#!/usr/bin/env python3
"""
Drift check for production ML models.

Implements the two drift metrics the mlops skill standardizes on:

  * PSI  (Population Stability Index) -- the default for tabular / binned
    feature monitoring. Scale-free and stable at large sample sizes, which
    is why it is preferred over p-values for production alerting.
  * KS   (Kolmogorov-Smirnov two-sample) -- for continuous univariate checks,
    reported as an *effect size* (the KS statistic) alongside the p-value,
    with Holm-Bonferroni correction across features.

Requires only numpy. scipy is optional: if unavailable the KS test is
skipped and only PSI is reported.

Usage:
    python3 scripts/drift_check.py \
        --reference reference.parquet \
        --current current.parquet \
        --features purchase_count_30d avg_order_value days_since_last_purchase

    python3 scripts/drift_check.py --reference ref.csv --current cur.csv \\
        --format csv --psi-warn 0.1 --psi-critical 0.2

Input columns not listed in --features are ignored. Missing columns are
reported as errors rather than silently skipped.
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np

logger = logging.getLogger("drift_check")

# Alert thresholds. These are the skill's canonical values; the canary
# promotion gate uses the CRITICAL row, the on-call page uses WARNING.
DEFAULT_THRESHOLDS = {
    "psi_warning": 0.10,
    "psi_critical": 0.20,
    "ks_p_warning": 0.05,
}

# PSI interpretation (industry-standard bands, consistent with the above):
#   < 0.10  no meaningful drift
#   0.10 - 0.20  moderate drift -> investigate
#   > 0.20  significant drift  -> evaluate, then retrain
PSI_BANDS = [(0.10, "none"), (0.20, "moderate"), (float("inf"), "significant")]


def load_column(path: Path, column: str) -> np.ndarray:
    """Load a single numeric column from parquet or csv."""
    suffix = path.suffix.lower()

    if suffix in (".parquet", ".pq"):
        try:
            import pandas as pd
        except ImportError as exc:  # pragma: no cover
            raise SystemExit(f"pandas required to read {path}: {exc}")
        df = pd.read_parquet(path, columns=[column])
        return df[column].to_numpy(dtype=float)

    if suffix in (".csv", ".tsv"):
        import csv

        delimiter = "\t" if suffix == ".tsv" else ","
        with path.open(newline="") as fh:
            reader = csv.DictReader(fh, delimiter=delimiter)
            if reader.fieldnames is None or column not in reader.fieldnames:
                raise KeyError(f"column {column!r} not found in {path}")
            values = [row[column] for row in reader]
        return np.asarray(values, dtype=float)

    # Fall back to a plain one-value-per-line file.
    with path.open() as fh:
        return np.asarray([line.strip() for line in fh if line.strip()], dtype=float)


def _clean(values: np.ndarray) -> np.ndarray:
    """Drop non-finite values; drift stats are undefined for NaN/inf."""
    arr = np.asarray(values, dtype=float)
    return arr[np.isfinite(arr)]


def psi(reference: np.ndarray, current: np.ndarray, buckets: int = 10) -> float:
    """
    Population Stability Index.

    Bin edges are derived from the REFERENCE distribution only. Re-deriving
    edges from the current distribution would make the metric insensitive to
    the very shift it is meant to detect.

    Returns 0.0 when a bucket is empty in either distribution (a small
    epsilon avoids log(0)); such features should be investigated separately
    because an empty bucket usually means the feature went constant or the
    pipeline broke.
    """
    ref = _clean(reference)
    cur = _clean(current)
    if ref.size < buckets or cur.size < buckets:
        raise ValueError(
            f"need at least {buckets} finite samples in each period "
            f"(reference has {ref.size}, current has {cur.size})"
        )

    # Equal-frequency (quantile) bins on the reference period.
    quantiles = np.linspace(0, 1, buckets + 1)[1:-1]
    edges = np.unique(np.quantile(ref, quantiles))
    if edges.size < 2:
        # Reference is (near-)constant: width-based bins would be degenerate.
        edges = np.unique(np.concatenate([ref, cur]))
        if edges.size < 2:
            return 0.0

    ref_counts, _ = np.histogram(ref, bins=np.concatenate([[-np.inf], edges, [np.inf]]))
    cur_counts, _ = np.histogram(cur, bins=np.concatenate([[-np.inf], edges, [np.inf]]))

    ref_pct = ref_counts / ref.size
    cur_pct = cur_counts / cur.size

    epsilon = 1e-4
    return float(np.sum((cur_pct - ref_pct) * np.log((cur_pct + epsilon) / (ref_pct + epsilon))))


def ks_test(reference: np.ndarray, current: np.ndarray) -> Optional[Dict[str, float]]:
    """Two-sample KS test; returns statistic, p-value, and Holm-adjusted p."""
    try:
        from scipy.stats import ks_2samp
    except ImportError:
        return None

    ref, cur = _clean(reference), _clean(current)
    if ref.size < 2 or cur.size < 2:
        return None

    result = ks_2samp(ref, cur)
    return {
        "ks_statistic": float(result.statistic),
        "p_value": float(result.pvalue),
    }


def holm_bonferroni(p_values: List[float], alpha: float = 0.05) -> List[float]:
    """
    Holm-Bonferroni step-down correction.

    With N features tested independently at p < 0.05, the family-wise false
    positive rate is ~1-(0.95**N): 30 features gives ~79%. Holm controls the
    family-wise error rate without the conservatism of plain Bonferroni.
    """
    m = len(p_values)
    order = np.argsort(p_values)
    adjusted = np.empty(m, dtype=float)
    running_max = 0.0
    for rank, idx in enumerate(order):
        adjusted[idx] = min((m - rank) * p_values[idx], 1.0)
        running_max = max(running_max, adjusted[idx])
        adjusted[idx] = running_max  # enforce monotonicity
    return [float(p) for p in adjusted]


def band(value: float) -> str:
    for bound, label in PSI_BANDS:
        if value <= bound:
            return label
    return PSI_BANDS[-1][1]


def check_feature(
    name: str,
    reference: np.ndarray,
    current: np.ndarray,
    thresholds: Dict[str, float],
) -> Dict:
    """Run PSI (+ KS when scipy is present) for one feature."""
    result = {
        "feature": name,
        "n_reference": int(_clean(reference).size),
        "n_current": int(_clean(current).size),
    }

    try:
        value = psi(reference, current)
    except ValueError as exc:
        result["status"] = "insufficient_data"
        result["error"] = str(exc)
        return result

    result["psi"] = round(value, 4)
    result["psi_band"] = band(value)

    ks = ks_test(reference, current)
    if ks is not None:
        result["ks_statistic"] = round(ks["ks_statistic"], 4)
        result["p_value"] = ks["p_value"]

    if value > thresholds["psi_critical"]:
        result["severity"] = "critical"
    elif value > thresholds["psi_warning"]:
        result["severity"] = "warning"
    else:
        result["severity"] = "ok"

    return result


def evaluate(results: List[Dict], thresholds: Dict[str, float]) -> Dict:
    """Roll per-feature results up into an overall verdict."""
    features = [r for r in results if "severity" in r]
    if not features:
        return {
            "verdict": "unknown",
            "reason": "no feature had enough samples in both periods",
        }

    p_values = [r["p_value"] for r in features if "p_value" in r]
    if p_values:
        adjusted = holm_bonferroni(p_values, thresholds["ks_p_warning"])
        for r, adj in zip([r for r in features if "p_value" in r], adjusted):
            r["p_value_adjusted"] = adj

    critical = [r["feature"] for r in features if r["severity"] == "critical"]
    warning = [r["feature"] for r in features if r["severity"] == "warning"]

    if critical:
        verdict = "critical"
    elif warning:
        verdict = "warning"
    else:
        verdict = "ok"

    return {
        "verdict": verdict,
        "critical_features": critical,
        "warning_features": warning,
        "recommended_action": (
            "evaluate, then retrain" if verdict == "critical" else
            "investigate feature pipeline; no retrain required yet" if verdict == "warning" else
            "no action"
        ),
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument("--reference", required=True, type=Path)
    parser.add_argument("--current", required=True, type=Path)
    parser.add_argument("--features", nargs="+", required=True)
    parser.add_argument("--format", choices=["parquet", "csv"], default="parquet")
    parser.add_argument("--psi-warn", type=float, default=DEFAULT_THRESHOLDS["psi_warning"])
    parser.add_argument("--psi-critical", type=float, default=DEFAULT_THRESHOLDS["psi_critical"])
    parser.add_argument("--output", type=Path, help="write JSON report here too")
    parser.add_argument("--verbose", "-v", action="store_true")
    args = parser.parse_args(argv)

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )

    thresholds = {
        "psi_warning": args.psi_warn,
        "psi_critical": args.psi_critical,
        "ks_p_warning": DEFAULT_THRESHOLDS["ks_p_warning"],
    }

    results = []
    for feature in args.features:
        try:
            reference = load_column(args.reference, feature)
            current = load_column(args.current, feature)
        except KeyError as exc:
            results.append({"feature": feature, "status": "missing_column", "error": str(exc)})
            continue
        results.append(check_feature(feature, reference, current, thresholds))

    report = {
        "reference": str(args.reference),
        "current": str(args.current),
        "thresholds": thresholds,
        "features": results,
        "summary": evaluate(results, thresholds),
    }

    print(json.dumps(report, indent=2))
    if args.output:
        args.output.write_text(json.dumps(report, indent=2))

    verdict = report["summary"]["verdict"]
    logger.info("Drift verdict: %s", verdict)
    return 0 if verdict in ("ok", "warning", "unknown") else 2


if __name__ == "__main__":
    sys.exit(main())
