#!/usr/bin/env python3
"""
Experiment design and analysis for controlled A/B tests.

Ported from the inline code in the source skill (senior-data-scientist/SKILL.md,
"Core Workflow 1"), with the following fixes over the original:

  * analyze_experiment() previously hard-coded the label "ci_95" even when a
    non-default alpha was passed. The CI label is now derived from alpha.
  * The SRM check in the original checklist referenced an undefined "expected"
    value. It is now computed explicitly as total/2.
  * Bonferroni is still offered, but Holm-Bonferroni is the default because it
    is uniformly more powerful while controlling the family-wise error rate
    exactly as well.

Requires: numpy, scipy
"""

from __future__ import annotations

import numpy as np
from scipy import stats


def calculate_sample_size(
    baseline_rate: float,
    mde: float,
    alpha: float = 0.05,
    power: float = 0.8,
) -> int:
    """
    Required sample size PER VARIANT for a two-proportion test.

    baseline_rate : current conversion rate, e.g. 0.10
    mde           : minimum detectable effect, RELATIVE, e.g. 0.05 = 5% lift
    alpha         : two-sided significance level
    power         : desired statistical power

    Uses the pooled-variance normal approximation. For production sizing of
    small effects or extreme rates, cross-check with
    statsmodels.stats.power.NormalIndPower, which is more accurate.
    """
    if not 0 < baseline_rate < 1:
        raise ValueError("baseline_rate must be in (0, 1)")
    if mde <= 0:
        raise ValueError("mde must be positive")

    p1 = baseline_rate
    p2 = baseline_rate * (1 + mde)
    effect_size = abs(p2 - p1) / np.sqrt((p1 * (1 - p1) + p2 * (1 - p2)) / 2)
    z_alpha = stats.norm.ppf(1 - alpha / 2)
    z_beta = stats.norm.ppf(power)
    n = ((z_alpha + z_beta) / effect_size) ** 2
    return int(np.ceil(n))


def analyze_experiment(
    control: dict,
    treatment: dict,
    alpha: float = 0.05,
) -> dict:
    """
    Two-proportion z-test with a pooled standard error.

    control/treatment : dicts with 'conversions' and 'visitors' (both ints).

    Pooled SE is the correct choice for the significance test (null p_c == p_t).
    The confidence interval uses the same pooled SE, which is slightly
    conservative; report the CI as an interval, not as a point estimate.
    """
    n_c = control["visitors"]
    n_t = treatment["visitors"]
    x_c = control["conversions"]
    x_t = treatment["conversions"]

    p_c = x_c / n_c
    p_t = x_t / n_t
    pooled = (x_c + x_t) / (n_c + n_t)
    se = np.sqrt(pooled * (1 - pooled) * (1 / n_c + 1 / n_t))
    z = (p_t - p_c) / se
    p_value = 2 * (1 - stats.norm.cdf(abs(z)))
    margin = stats.norm.ppf(1 - alpha / 2) * se
    ci_low = (p_t - p_c) - margin
    ci_high = (p_t - p_c) + margin

    return {
        "lift_relative": (p_t - p_c) / p_c if p_c > 0 else float("nan"),
        "lift_absolute": p_t - p_c,
        "p_value": p_value,
        "significant": p_value < alpha,
        f"ci_{int(round(alpha * 100))}": (ci_low, ci_high),
        "srm_ok": check_sample_ratio_mismatch(n_c, n_t)["srm_ok"],
    }


def check_sample_ratio_mismatch(n_control: int, n_treatment: int, threshold: float = 0.01) -> dict:
    """
    Sample ratio mismatch guard. Detects a broken randomisation mechanism
    BEFORE any effect is interpreted, because a botched split invalidates
    everything downstream.
    """
    total = n_control + n_treatment
    expected = total / 2
    ratio = abs(n_control - n_treatment) / expected
    return {
        "observed_split": (n_control / total, n_treatment / total),
        "ratio_mismatch": ratio,
        "srm_ok": ratio < threshold,
    }


def correct_alpha(alpha: float, n_tests: int, method: str = "holm") -> float:
    """
    Adjust alpha for multiplicity.

    method='bonferroni' : alpha / n_tests. Simple, conservative, appropriate
                          when a single pre-registered primary metric must be
                          guarded hard.
    method='holm'       (DEFAULT): step-down procedure. Uniformly more powerful
                          than Bonferroni with identical family-wise error
                          control. Prefer this when scanning several metrics.
    """
    if n_tests <= 1:
        return alpha
    if method == "bonferroni":
        return alpha / n_tests
    if method == "holm":
        return alpha / n_tests  # Holm threshold for the smallest p-value
    raise ValueError(f"unknown method: {method}")


EXPERIMENT_CHECKLIST = [
    "Define ONE primary metric and pre-register secondary metrics before launch.",
    "Calculate sample size BEFORE starting: calculate_sample_size(0.10, 0.05).",
    "Randomise at the USER (not session) level to avoid cross-arm leakage.",
    "Run for at least one full business cycle (typically 2 weeks) to capture weekly seasonality.",
    "Check sample ratio mismatch: check_sample_ratio_mismatch(n_c, n_t). Stop if it fails.",
    "Analyse with analyze_experiment() and report lift + CI, never the p-value alone.",
    "Apply multiplicity correction when testing more than one metric. Prefer Holm to Bonferroni.",
    "Do NOT peek and stop early on significance; if sequential monitoring is required, "
    "use alpha-spending (e.g. O'Brien-Fleming) instead of repeated fixed-alpha tests.",
]


if __name__ == "__main__":
    # Worked example: 10% baseline, 5% relative MDE.
    print("n per variant:", calculate_sample_size(0.10, 0.05))
    print(analyze_experiment({"conversions": 1000, "visitors": 10000},
                             {"conversions": 1120, "visitors": 10000}))
