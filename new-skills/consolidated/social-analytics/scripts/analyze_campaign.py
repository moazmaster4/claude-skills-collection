#!/usr/bin/env python3
"""
analyze_campaign.py — Social media campaign performance analyzer.
100% stdlib, no pip installs required.

Usage:
    python3 analyze_campaign.py assets/sample_input.json
    python3 analyze_campaign.py assets/sample_input.json --json
    python3 analyze_campaign.py -                     # read campaign JSON from stdin
    python3 analyze_campaign.py campaign.json --value-method tiered   # default
    python3 analyze_campaign.py campaign.json --value-method flat     # legacy $2.50/engagement
    python3 analyze_campaign.py --check               # self-test against the expected fixture

Input format (see assets/sample_input.json):
    {
      "platform": "instagram",
      "total_spend": 500,
      "posts": [
        {"post_id": "...", "likes": 342, "comments": 28, "shares": 15,
         "saves": 45, "reach": 5200, "impressions": 8500, "clicks": 120}
      ]
    }

Notes:
- Engagement rate = (likes + comments + shares + saves) / reach x 100.
  Saves ARE counted as engagements; the original shipped script omitted saves
  from campaign-level totals, which contradicted its own per-post formula and
  its own expected_output fixture. This version counts saves consistently.
- ROI from --value-method tiered is an ESTIMATE based on proxy engagement
  values, not measured revenue. When real revenue is available, report
  ROAS = revenue / ad spend instead and say so.
- Benchmarks are loaded from references/benchmarks.json, which is the
  machine-readable mirror of references/platform-benchmarks.md. The original
  shipped script hard-coded benchmarks that contradicted its own reference
  file (LinkedIn 0.54% vs 2.0%, Twitter CTR 1.64% vs 0.86%); loading them from
  one file keeps the two from drifting apart again. If the file is missing or
  unreadable, the built-in defaults below are used and a warning is printed.
"""

import argparse
import json
import os
import sys

# Engagement value estimates (proxy, not revenue). See SKILL.md "ROI Calculation".
TIERED_VALUE = {
    "like": 0.50,
    "comment": 2.00,
    "share": 5.00,
    "save": 3.00,
    "click": 1.50,
}
FLAT_VALUE_PER_ENGAGEMENT = 2.50  # legacy shortcut, kept for comparability

# Fallback benchmarks, used only if references/benchmarks.json cannot be read.
# These MUST mirror the averages in references/benchmarks.json.
DEFAULT_BENCHMARKS = {
    "instagram": {"engagement_rate": 1.22, "ctr": 0.22, "cpc": 1.20},
    "facebook": {"engagement_rate": 0.07, "ctr": 0.90, "cpc": 0.97},
    "twitter": {"engagement_rate": 0.05, "ctr": 0.86, "cpc": 0.38},
    "x": {"engagement_rate": 0.05, "ctr": 0.86, "cpc": 0.38},
    "linkedin": {"engagement_rate": 2.00, "ctr": 0.44, "cpc": 5.26},
    "tiktok": {"engagement_rate": 5.96, "ctr": 0.30, "cpc": 1.00},
    "youtube": {"engagement_rate": None, "ctr": None, "cpc": None},
}

# Generic performance bands, used ONLY when the platform has no benchmark.
GENERIC_ER_BANDS = [
    (6.0, "excellent"),
    (3.0, "good"),
    (1.0, "average"),
    (0.0, "poor"),
]

# Flat CPC warning threshold, used only when the platform has no CPC benchmark.
GENERIC_HIGH_CPC = 1.00

BENCHMARKS_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "references", "benchmarks.json"
)

ENGAGEMENT_KEYS = ("likes", "comments", "shares", "saves")


def safe_divide(numerator, denominator, default=0.0):
    return numerator / denominator if denominator else default


def load_benchmarks():
    """Load platform benchmarks from references/benchmarks.json.

    Returns (benchmarks, source_note). Falls back to DEFAULT_BENCHMARKS if the
    file is missing or malformed — never silently invents a benchmark.
    """
    try:
        with open(BENCHMARKS_PATH) as f:
            data = json.load(f)
    except FileNotFoundError:
        return dict(DEFAULT_BENCHMARKS), \
            f"WARNING: {BENCHMARKS_PATH} not found — using built-in defaults; " \
            "the benchmark file and the reference doc may have drifted apart."
    except (json.JSONDecodeError, OSError) as exc:
        return dict(DEFAULT_BENCHMARKS), \
            f"WARNING: could not read {BENCHMARKS_PATH} ({exc}) — using built-in defaults."

    benchmarks = {}
    for table, key in (("engagement_rate", "engagement_rate"), ("ctr_organic", "ctr")):
        for platform, row in (data.get(table) or {}).items():
            avg = (row or {}).get("average")
            if avg is not None:
                benchmarks.setdefault(platform.lower(), {})[key] = avg
    for platform, row in (data.get("cpc") or {}).items():
        avg = (row or {}).get("average")
        if avg is not None:
            benchmarks.setdefault(platform.lower(), {})["cpc"] = avg

    # Any platform present in the data but absent from the benchmark file keeps
    # its entry so it is still recognized, with no benchmark values.
    for platform in DEFAULT_BENCHMARKS:
        benchmarks.setdefault(platform.lower(), {})

    return benchmarks, f"Benchmarks loaded from {BENCHMARKS_PATH}."


def total_engagements(post):
    return sum(post.get(k, 0) or 0 for k in ENGAGEMENT_KEYS)


def engagement_rate(post):
    return safe_divide(total_engagements(post), post.get("reach") or 0) * 100


def ctr(post):
    return safe_divide(post.get("clicks") or 0, post.get("impressions") or 0) * 100


def validate(campaign, benchmarks):
    """Return a list of problems. Empty list means the data is analyzable."""
    problems = []
    platform = (campaign.get("platform") or "").lower()
    posts = campaign.get("posts") or []

    if not platform:
        problems.append("Missing 'platform'.")
    elif platform not in benchmarks:
        problems.append(f"Unrecognized platform '{platform}' — benchmark comparison will be skipped.")
    if not isinstance(posts, list) or not posts:
        problems.append("'posts' is missing or empty — nothing to analyze.")
        return problems

    for i, post in enumerate(posts):
        label = post.get("post_id", f"post[{i}]")
        if not post.get("reach"):
            problems.append(f"{label}: reach is missing or 0 (engagement rate would divide by zero).")
        for k in ("likes", "comments", "shares", "saves", "clicks", "impressions"):
            v = post.get(k)
            if v is not None and v < 0:
                problems.append(f"{label}: {k} is negative.")
    return problems


def campaign_metrics(campaign):
    posts = campaign.get("posts") or []
    totals = {k: sum(p.get(k, 0) or 0 for p in posts) for k in
              ("likes", "comments", "shares", "saves", "reach", "impressions", "clicks")}
    engagements = sum(total_engagements(p) for p in posts)
    return {
        "platform": (campaign.get("platform") or "unknown").lower(),
        "total_posts": len(posts),
        "total_engagements": engagements,
        "total_reach": totals["reach"],
        "total_impressions": totals["impressions"],
        "total_clicks": totals["clicks"],
        "avg_engagement_rate": round(safe_divide(engagements, totals["reach"]) * 100, 2),
        "ctr": round(safe_divide(totals["clicks"], totals["impressions"]) * 100, 2),
        # Reach rate needs follower count, which campaigns rarely include.
        "note": "avg_engagement_rate is reach-weighted; per-post rates are unweighted means only if requested",
    }


def roi_metrics(campaign, method="tiered"):
    metrics = campaign_metrics(campaign)
    spend = campaign.get("total_spend") or 0
    engagements = metrics["total_engagements"]
    clicks = metrics["total_clicks"]

    if method == "flat":
        value = engagements * FLAT_VALUE_PER_ENGAGEMENT
    else:
        totals = {k: sum(p.get(k, 0) or 0 for p in (campaign.get("posts") or []))
                  for k in ("likes", "comments", "shares", "saves", "clicks")}
        value = (totals["likes"] * TIERED_VALUE["like"]
                 + totals["comments"] * TIERED_VALUE["comment"]
                 + totals["shares"] * TIERED_VALUE["share"]
                 + totals["saves"] * TIERED_VALUE["save"]
                 + totals["clicks"] * TIERED_VALUE["click"])

    roi_pct = safe_divide(value - spend, spend) * 100
    return {
        "total_spend": round(spend, 2),
        "cost_per_engagement": round(safe_divide(spend, engagements), 2),
        "cost_per_click": round(safe_divide(spend, clicks), 2),
        "cpm": round(safe_divide(spend, metrics["total_impressions"]) * 1000, 2),
        "estimated_engagement_value": round(value, 2),
        "value_method": method,
        "roi_percentage": round(roi_pct, 2) if spend else None,
    }


def benchmark_comparison(metrics, benchmarks):
    platform = metrics["platform"]
    bench = benchmarks.get(platform, {})
    er_bench, ctr_bench = bench.get("engagement_rate"), bench.get("ctr")
    result = {}

    if er_bench is None:
        result["engagement_status"] = "no_platform_benchmark"
        result["engagement_note"] = (
            f"No engagement benchmark for '{platform}'. Falling back to generic bands; "
            "treat the rating as indicative only."
        )
        actual = metrics["avg_engagement_rate"]
        for threshold, label in GENERIC_ER_BANDS:
            if actual >= threshold:
                result["engagement_status"] = label
                break
    else:
        actual = metrics["avg_engagement_rate"]
        result["engagement_status"] = (
            "excellent" if actual >= er_bench * 1.5
            else "good" if actual >= er_bench
            else "below_average"
        )
        result["engagement_benchmark_pct"] = er_bench
        result["engagement_actual_pct"] = actual
        result["engagement_multiple_of_benchmark"] = round(safe_divide(actual, er_bench), 2)

    if ctr_bench is None:
        result["ctr_status"] = "no_platform_benchmark"
    else:
        actual = metrics["ctr"]
        result["ctr_status"] = (
            "excellent" if actual >= ctr_bench * 1.5
            else "good" if actual >= ctr_bench
            else "below_average"
        )
        result["ctr_benchmark_pct"] = ctr_bench
        result["ctr_actual_pct"] = actual
    return result


def top_posts(campaign, metric="engagement_rate", limit=5):
    posts = []
    for i, post in enumerate(campaign.get("posts") or []):
        copy = dict(post)
        copy["engagement_rate"] = round(engagement_rate(post), 2)
        copy["ctr"] = round(ctr(post), 2)
        copy.setdefault("post_id", f"post[{i}]")
        posts.append(copy)
    key = "engagement_rate" if metric == "engagement_rate" else metric
    posts.sort(key=lambda p: p.get(key, 0), reverse=True)  # descending — best first
    return posts[:limit]


def recommendations(metrics, roi, benchmark, benchmarks):
    recs = []
    platform = metrics["platform"]
    cpc = roi.get("cost_per_click") or 0
    roi_pct = roi.get("roi_percentage")

    if benchmark.get("engagement_status") == "below_average":
        recs.append(
            "Engagement rate is below the platform average. Audit the last 20 posts for patterns: "
            "which got engagement, which did not, and what differs (format, hook, length, time of day)."
        )
    if benchmark.get("ctr_status") == "below_average":
        recs.append(
            "Click-through rate is below the platform average. Strengthen the CTA, tighten the "
            "hook-to-link promise, and check that the post's topic matches the landing page."
        )

    # Cost thresholds are platform-relative, not a universal dollar figure. A
    # $1.16 CPC is below Instagram's average and above Twitter's; a flat cutoff
    # would mislabel one of them. Only fall back to the generic threshold when
    # the platform has no benchmark at all.
    avg_cpc = benchmarks.get(platform, {}).get("cpc")
    if avg_cpc and cpc > avg_cpc:
        recs.append(
            f"Cost per click (${cpc:.2f}) is above the platform average (${avg_cpc:.2f}). "
            "Refine audience targeting, test alternate creatives, and review bidding."
        )
    elif avg_cpc is None and cpc > GENERIC_HIGH_CPC:
        recs.append(
            f"Cost per click (${cpc:.2f}) exceeds the generic ${GENERIC_HIGH_CPC:.2f} threshold; "
            "no platform benchmark is available to judge it against. Check the platform's own "
            "average CPC before treating this as a problem."
        )

    if roi_pct is not None and roi_pct < 100:
        recs.append(
            f"Estimated ROI ({roi_pct:.1f}%) is under 100% on the proxy value model. This is a "
            "signal to check real revenue, not a verdict — if revenue data exists, recompute as "
            "ROAS = revenue / spend."
        )
    elif roi_pct is not None and roi_pct > 200:
        recs.append(
            f"Estimated ROI ({roi_pct:.1f}%) is strong on the proxy model. Verify with revenue "
            "data before scaling budget; proxy value overstates ROI when engagement is high but "
            "conversion is not tracked."
        )
    if metrics["total_posts"] < 10:
        recs.append(
            "Fewer than 10 posts in this campaign: per-post rankings are noisy. Treat the top/bottom "
            "split as a hypothesis, not a finding."
        )
    if not recs:
        recs.append(
            "No critical issues on the metrics available. Continue current strategy and test minor "
            "variations; re-run after 2 weeks to confirm the trend."
        )
    return recs


def analyze(campaign, method="tiered", benchmarks=None):
    if benchmarks is None:
        benchmarks, _ = load_benchmarks()
    metrics = campaign_metrics(campaign)
    roi = roi_metrics(campaign, method=method)
    benchmark = benchmark_comparison(metrics, benchmarks)
    recs = recommendations(metrics, roi, benchmark, benchmarks)

    statuses = [benchmark.get("engagement_status"), benchmark.get("ctr_status")]
    if statuses == ["excellent", "excellent"]:
        health = "excellent"
    elif all(s in ("good", "excellent") for s in statuses):
        health = "good"
    else:
        health = "needs_improvement"

    return {
        "campaign_metrics": metrics,
        "roi_metrics": roi,
        "benchmark_comparison": benchmark,
        "top_posts": top_posts(campaign),
        "bottom_posts": top_posts(campaign)[::-1][:3],
        "insights": {
            "overall_health": health,
            "recommendations": recs,
        },
    }


def render_text(result):
    m = result["campaign_metrics"]
    r = result["roi_metrics"]
    b = result["benchmark_comparison"]
    lines = []
    lines.append("=" * 68)
    lines.append("  SOCIAL CAMPAIGN ANALYSIS")
    lines.append("=" * 68)
    lines.append(f"  Platform      : {m['platform']}")
    lines.append(f"  Posts         : {m['total_posts']}")
    lines.append(f"  Engagements   : {m['total_engagements']:,}")
    lines.append(f"  Reach         : {m['total_reach']:,}")
    lines.append(f"  Eng. rate     : {m['avg_engagement_rate']:.2f}%")
    lines.append(f"  CTR           : {m['ctr']:.2f}%")
    if r.get("roi_percentage") is not None:
        lines.append(f"  Spend         : ${r['total_spend']:.2f}")
        lines.append(f"  CPE / CPC     : ${r['cost_per_engagement']:.2f} / ${r['cost_per_click']:.2f}")
        lines.append(f"  Est. value    : ${r['estimated_engagement_value']:.2f} "
                     f"({r['value_method']} proxy)")
        lines.append(f"  Est. ROI      : {r['roi_percentage']:.1f}%  [PROXY — not revenue]")
    lines.append("")
    lines.append(f"  Health        : {result['insights']['overall_health']}")
    for k in ("engagement_status", "ctr_status"):
        status = b.get(k)
        bench = b.get(k.replace("_status", "_benchmark_pct"))
        if status and bench is not None:
            lines.append(f"  {k:14s}: {status}  (benchmark {bench}%)")
        elif status:
            lines.append(f"  {k:14s}: {status}")
    lines.append("")
    lines.append("  TOP POSTS (by engagement rate, descending):")
    for p in result["top_posts"]:
        lines.append(f"    {p.get('post_id')}: {p['engagement_rate']:.2f}% ER, "
                     f"{p.get('ctr', 0):.2f}% CTR, reach {p.get('reach', 0):,}")
    lines.append("")
    lines.append("  RECOMMENDATIONS:")
    for i, rec in enumerate(result["insights"]["recommendations"], 1):
        lines.append(f"    {i}. {rec}")
    lines.append("")
    return "\n".join(lines)


def self_test(benchmarks):
    """Verify the analyzer reproduces assets/expected_output.json.

    Run with --check. This guards the three corrections this skill made
    (saves counted, tiered value model, descending top-posts order) against
    silently regressing.
    """
    here = os.path.dirname(os.path.abspath(__file__))
    try:
        with open(os.path.join(here, "..", "assets", "sample_input.json")) as f:
            campaign = json.load(f)
        with open(os.path.join(here, "..", "assets", "expected_output.json")) as f:
            expected = json.load(f)
    except OSError as exc:
        print(f"SELF-TEST ERROR: fixture missing ({exc})", file=sys.stderr)
        return 1

    result = analyze(campaign, method="tiered", benchmarks=benchmarks)
    cm, rm = result["campaign_metrics"], result["roi_metrics"]
    failures = []

    def check(label, got, want):
        if got != want:
            failures.append(f"{label}: got {got!r}, expected {want!r}")

    ecm, erm = expected["campaign_metrics"], expected["roi_metrics"]
    check("total_engagements", cm["total_engagements"], ecm["total_engagements"])
    check("avg_engagement_rate", cm["avg_engagement_rate"], ecm["avg_engagement_rate"])
    check("ctr", cm["ctr"], ecm["ctr"])
    check("cost_per_engagement", rm["cost_per_engagement"], erm["cost_per_engagement"])
    check("cost_per_click", rm["cost_per_click"], erm["cost_per_click"])
    check("estimated_engagement_value", rm["estimated_engagement_value"],
          erm["estimated_engagement_value"])
    check("roi_percentage", rm["roi_percentage"], erm["roi_percentage"])
    check("overall_health", result["insights"]["overall_health"],
          expected["insights"]["overall_health"])
    check("top_post_order", [p["post_id"] for p in result["top_posts"]],
          [p["post_id"] for p in expected["top_posts"]])

    if failures:
        print("SELF-TEST FAILED", file=sys.stderr)
        for f_ in failures:
            print("  - " + f_, file=sys.stderr)
        return 1
    print("SELF-TEST PASSED: analyzer reproduces assets/expected_output.json "
          "(1521 engagements incl. saves, 8.36% ER, 333.5% tiered ROI).")
    return 0


def main():
    parser = argparse.ArgumentParser(
        description="Analyze social media campaign performance with benchmarks and ROI.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("input", nargs="?", default="-",
                        help="Path to campaign JSON, or '-' for stdin")
    parser.add_argument("--json", action="store_true",
                        help="Output full analysis as JSON")
    parser.add_argument("--value-method", choices=["tiered", "flat"], default="tiered",
                        help="ROI proxy: tiered (per-action values) or flat ($2.50/engagement)")
    parser.add_argument("--check", action="store_true",
                        help="Self-test: verify the analyzer reproduces assets/expected_output.json")
    args = parser.parse_args()

    benchmarks, source_note = load_benchmarks()
    if source_note.startswith("WARNING"):
        print(source_note, file=sys.stderr)

    if args.check:
        return self_test(benchmarks)

    raw = sys.stdin.read() if args.input == "-" else open(args.input).read()
    try:
        campaign = json.loads(raw)
    except json.JSONDecodeError as e:
        print(f"ERROR: input is not valid JSON: {e}", file=sys.stderr)
        return 2

    problems = validate(campaign, benchmarks)
    for p in problems:
        print(f"WARNING: {p}", file=sys.stderr)
    if any("nothing to analyze" in p or "reach is missing" in p for p in problems):
        print("ERROR: input data is not analyzable. Fix the warnings above.", file=sys.stderr)
        return 1

    result = analyze(campaign, method=args.value_method, benchmarks=benchmarks)
    print(json.dumps(result, indent=2) if args.json else render_text(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
