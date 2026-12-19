#!/usr/bin/env python3
"""
CAC (Customer Acquisition Cost) Calculator — 100% stdlib, no pip installs.

Usage:
    python3 calculate_cac.py                                    # demo mode (embedded sample)
    python3 calculate_cac.py --spend 40000 --customers 50        # quick blended CAC
    python3 calculate_cac.py --channels channels.json            # per-channel + blended CAC
    python3 calculate_cac.py --channels channels.json --json     # machine-readable output

channels.json format:
    [
      {"channel": "LinkedIn Ads", "spend": 15000, "customers": 10},
      {"channel": "Google Search", "spend": 12000, "customers": 20}
    ]

Quick mode (--spend/--customers, with optional --channel NAME) reports a single
channel's CAC; without --channels it reports blended CAC for the whole budget.
"""

import argparse
import json
import sys

BENCHMARKS = {
    "linkedin": (150, 400),
    "google search": (80, 250),
    "google display": (50, 150),
    "meta": (60, 200),
    "seo/organic": (50, 150),
    "partnerships": (100, 300),
    "email": (20, 80),
}
BLENDED_TARGET = 300


def calculate_cac(total_spend: float, customers_acquired: int) -> float:
    """Calculate CAC for a single bucket."""
    if customers_acquired <= 0:
        return 0.0
    return round(total_spend / customers_acquired, 2)


def calculate_channel_cac(channel_data: list) -> dict:
    """Calculate CAC per channel plus the blended figure."""
    results = {}
    total_spend = 0.0
    total_customers = 0

    for channel in channel_data:
        name = channel["channel"]
        spend = float(channel["spend"])
        customers = int(channel["customers"])
        results[name] = {
            "spend": spend,
            "customers": customers,
            "cac": calculate_cac(spend, customers),
        }
        total_spend += spend
        total_customers += customers

    results["blended"] = {
        "total_spend": total_spend,
        "total_customers": total_customers,
        "blended_cac": calculate_cac(total_spend, total_customers),
    }
    return results


def _lookup_benchmark(name: str):
    """Find the benchmark band for a channel name, tolerating extra words."""
    key = name.lower().strip()
    if key in BENCHMARKS:
        return key
    for band in BENCHMARKS:
        if band in key or key in band:
            return band
    return None


def _bench_line(name: str, cac: float) -> str:
    """Compare one CAC against its benchmark band, if known."""
    band = _lookup_benchmark(name)
    if not band:
        return ""
    lo, hi = BENCHMARKS[band]
    if cac > hi:
        return f"  above the {band} band of ${lo}-${hi} -- investigate or reduce spend"
    if cac < lo:
        return f"  below the {band} band of ${lo}-${hi} -- room to scale"
    return f"  within the {band} band of ${lo}-${hi}"


def print_results(results: dict, spend_label: str = "") -> None:
    print("\n" + "=" * 60)
    print("CAC CALCULATION RESULTS" + (f"  ({spend_label})" if spend_label else ""))
    print("=" * 60 + "\n")

    for channel, data in results.items():
        if channel == "blended":
            print("-" * 60)
            print("BLENDED")
            print(f"  Total Spend:      ${data['total_spend']:,.2f}")
            print(f"  Total Customers:  {data['total_customers']:,}")
            print(f"  Blended CAC:      ${data['blended_cac']:,.2f}")
            print(f"  Target:           <${BLENDED_TARGET} (Series A B2B SaaS)")
        else:
            print(f"{channel.upper()}")
            print(f"  Spend:     ${data['spend']:,.2f}")
            print(f"  Customers: {data['customers']:,}")
            print(f"  CAC:       ${data['cac']:,.2f}")
            note = _bench_line(channel, data["cac"])
            if note:
                print(note)
            print()


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Calculate blended and channel-specific CAC (stdlib only).",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("--spend", type=float, default=None,
                        help="Total spend (quick mode: single blended bucket)")
    parser.add_argument("--customers", type=int, default=None,
                        help="Total customers acquired (quick mode)")
    parser.add_argument("--channel", type=str, default=None,
                        help="Name the single channel in quick mode (e.g. 'LinkedIn Ads')")
    parser.add_argument("--channels", type=str, default=None,
                        help="Path to JSON file with a list of {channel, spend, customers}")
    parser.add_argument("--json", action="store_true",
                        help="Output results as JSON")
    args = parser.parse_args()

    if args.channels:
        try:
            with open(args.channels) as f:
                channel_data = json.load(f)
        except FileNotFoundError:
            print(f"Error: {args.channels} not found", file=sys.stderr)
            return 1
        except json.JSONDecodeError as exc:
            print(f"Error: invalid JSON in {args.channels}: {exc}", file=sys.stderr)
            return 1
        if not isinstance(channel_data, list) or not channel_data:
            print("Error: --channels expects a non-empty JSON array", file=sys.stderr)
            return 1
        results = calculate_channel_cac(channel_data)
        label = ""
    elif args.spend is not None and args.customers is not None:
        name = args.channel or "blended"
        results = calculate_channel_cac(
            [{"channel": name, "spend": args.spend, "customers": args.customers}]
        )
        label = "quick mode"
    else:
        print("[Using embedded sample channel data -- pass --channels or "
              "--spend/--customers for real numbers]\n")
        results = calculate_channel_cac([
            {"channel": "LinkedIn Ads", "spend": 15000, "customers": 10},
            {"channel": "Google Search", "spend": 12000, "customers": 20},
            {"channel": "SEO/Organic", "spend": 5000, "customers": 15},
            {"channel": "Partnerships", "spend": 3000, "customers": 5},
        ])
        label = "demo mode"

    if args.json:
        print(json.dumps(results, indent=2))
    else:
        print_results(results, label)

    print("=" * 60)
    print("B2B SAAS BENCHMARKS (Series A) -- reference bands, not targets:")
    print("=" * 60)
    for name, (lo, hi) in BENCHMARKS.items():
        print(f"  {name:<16} ${lo}-${hi}")
    print(f"  {'blended target':<16} <${BLENDED_TARGET}")
    print("\nNote: benchmarks are directional. Compare CAC against your own LTV, "
          "not against these bands alone.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
