#!/usr/bin/env python3
"""
Causal inference on observational data: difference-in-differences.

Ported from the inline code in the source skill (senior-data-scientist/SKILL.md,
"Core Workflow 4"), with these fixes:

  * Clustered standard errors are now a first-class option rather than a
    checklist afterthought. With panel data, HC3 alone leaves standard errors
    badly understated because repeated observations per unit are correlated.
    Cluster at the unit level by default when units are observed in both
    periods.
  * Added an explicit parallel-trends diagnostic, because a DiD estimate is
    meaningless without it and the original only mentioned it in prose.

Requires: statsmodels, pandas, numpy
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf


def diff_in_diff(
    df: pd.DataFrame,
    outcome: str,
    treatment_col: str,
    post_col: str,
    controls: list | None = None,
    cluster_col: str | None = None,
) -> dict:
    """
    Estimate the ATT via OLS difference-in-differences.

    df must contain: outcome, treatment_col (0/1), post_col (0/1).

    cluster_col : unit identifier for clustered SEs. Pass it for panel data;
                  leave None only for repeated cross-sections where no unit
                  appears in both periods.

    Returns the treatment x post interaction coefficient, its p-value, and CI.
    """
    covariates = " + ".join(controls) if controls else ""
    formula = (
        f"{outcome} ~ {treatment_col} * {post_col}"
        + (f" + {covariates}" if covariates else "")
    )

    if cluster_col is not None:
        result = smf.ols(formula, data=df).fit(
            cov_type="cluster",
            cov_kwds={"groups": df[cluster_col]},
        )
    else:
        result = smf.ols(formula, data=df).fit(cov_type="HC3")

    interaction = f"{treatment_col}:{post_col}"
    return {
        "att": result.params[interaction],
        "p_value": result.pvalues[interaction],
        "ci_95": result.conf_int().loc[interaction].tolist(),
        "se_type": "clustered" if cluster_col is not None else "HC3",
        "summary": result.summary(),
    }


def check_parallel_trends(
    df: pd.DataFrame,
    outcome: str,
    treatment_col: str,
    time_col: str,
    pre_period_end,
) -> dict:
    """
    Pre-trend test: regress outcome on time x treatment in the PRE period only.

    A statistically significant pre-period treatment-time coefficient means the
    parallel trends assumption fails, and the DiD estimate is not credible
    regardless of its p-value. Treat a PASS here as necessary, not sufficient.
    """
    pre = df[df[time_col] <= pre_period_end].copy()
    pre["t_centered"] = pd.to_datetime(pre[time_col]).astype("int64") / 1e9
    pre["t_centered"] = (pre["t_centered"] - pre["t_centered"].min()) / (86400 * 365)

    formula = f"{outcome} ~ t_centered * {treatment_col}"
    result = smf.ols(formula, data=pre).fit(cov_type="HC3")
    term = f"{treatment_col}:t_centered"

    return {
        "pre_trend_coef": result.params[term],
        "p_value": result.pvalues[term],
        "parallel_trends_plausible": result.pvalues[term] > 0.05,
        "n_pre_periods": pre[time_col].nunique(),
    }


CAUSAL_CHECKLIST = [
    "Validate parallel trends in the pre-period BEFORE trusting a DiD estimate.",
    "Cluster standard errors at the unit level for panel data. HC3 alone is not enough.",
    "Use HC3 robust standard errors for repeated cross-sections to handle heteroskedasticity.",
    "If treatment and control differ at baseline, consider propensity score matching or "
    "inverse probability weighting, and report the covariate-balance check.",
    "Report the ATT with its confidence interval, not just statistical significance.",
    "Beware staggered adoption: two-way fixed effects with staggered rollouts can be biased. "
    "Use an event-study or a design that is robust to heterogeneous treatment effects.",
]


if __name__ == "__main__":
    rng = np.random.default_rng(0)
    n_units, periods = 200, 4
    rows = []
    for u in range(n_units):
        treated = u < 100
        for p in range(periods):
            post = p >= 2
            base = 10.0 + 2.0 * p + (1.5 if treated else 0.0)
            eff = 3.0 if (treated and post) else 0.0
            rows.append({"unit": u, "period": p, "treated": int(treated),
                         "post": int(post), "y": base + eff + rng.normal(0, 1)})
    panel = pd.DataFrame(rows)

    print(diff_in_diff(panel, "y", "treated", "post", cluster_col="unit")["att"])
    print(check_parallel_trends(panel, "y", "treated", "period", pre_period_end=1))
