#!/usr/bin/env python3
"""
arr_waterfall.py — ARR waterfall, NRR, burn multiple, and runway for board decks.

Part of the board-deck-creation skill. Implements the arithmetic defined in
references/deck-frameworks.md.

THE RULE THIS SCRIPT ENFORCES: never invent a number. Any input not supplied is
reported as [TBD] in the output, exactly as the skill promises. The script will
not interpolate, estimate, or fall back to a "typical" value. Run it against the
worked example in the reference file to verify:

    python3 arr_waterfall.py --starting 1970000 --new 480000 --expansion 120000 \
        --churned 90000 --contraction 35000 --net-burn 855000 --monthly-burn 285000 \
        --cash 3990000

Usage:
    python3 arr_waterfall.py --starting 1970000 --new 480000 --expansion 120000 \
        --churned 90000 --contraction 35000
    python3 arr_waterfall.py --all-from-json deck_inputs.json
"""
import argparse
import json
import sys

TBD = "[TBD]"


def num(value):
    """Return a float, or None if the value is absent/empty/placeholder."""
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip()
    if text == "" or text.upper() == TBD or text.upper() == "N/A":
        return None
    text = text.replace(",", "").replace("$", "").replace("%", "")
    try:
        return float(text)
    except ValueError:
        return None


def money(value):
    return TBD if value is None else f"${value:,.0f}"


def ratio(value, places=2):
    return TBD if value is None else f"{value:.{places}f}x"


def pct(value, places=1):
    return TBD if value is None else f"{value:.{places}f}%"


def build_waterfall(starting, new, expansion, churned, contraction):
    """Reconcile the ARR waterfall. Returns (ending, missing) where missing lists
    the movement lines that were not supplied."""
    missing = []
    for label, v in (("new", new), ("expansion", expansion),
                     ("churned", churned), ("contraction", contraction)):
        if v is None:
            missing.append(label)

    if starting is None:
        return None, missing, ["starting ARR"]

    ending = starting
    for v in (new, expansion):
        if v is not None:
            ending += v
    for v in (churned, contraction):
        if v is not None:
            ending -= v
    return ending, missing, []


def nrr(starting, expansion, churned, contraction, ending, new):
    """NRR excludes new-logo ARR. Two equivalent forms; both are computed and
    cross-checked when the inputs allow."""
    if starting in (None, 0):
        return None, None
    direct = None
    if None not in (expansion, churned, contraction):
        direct = 100.0 * (starting + expansion - churned - contraction) / starting
    indirect = None
    if None not in (ending, new):
        indirect = 100.0 * (ending - new) / starting
    if direct is not None and indirect is not None and abs(direct - indirect) > 0.5:
        print(
            f"WARNING: NRR forms disagree — direct {direct:.4f} vs indirect "
            f"{indirect:.4f}. The waterfall does not reconcile. Check the inputs.",
            file=sys.stderr,
        )
    return direct, indirect


def burn_multiple(net_burn, net_new_arr):
    if net_burn is None or net_new_arr in (None, 0):
        return None
    return net_burn / net_new_arr


def runway(cash, monthly_burn):
    if cash is None or monthly_burn in (None, 0):
        return None
    return cash / monthly_burn


def status_nrr(value):
    if value is None:
        return TBD
    if value >= 110:
        return "healthy (>=110%)"
    if value >= 100:
        return "watch (100-110%)"
    return "FLAG: installed base is shrinking (<100%)"


def load_json(path):
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def render(args):
    starting = num(args.starting)
    new = num(args.new)
    expansion = num(args.expansion)
    churned = num(args.churned)
    contraction = num(args.contraction)
    net_burn = num(args.net_burn)
    cash = num(args.cash)
    monthly_burn = num(args.monthly_burn)

    ending, missing_lines, fatal = build_waterfall(starting, new, expansion,
                                                   churned, contraction)
    net_new = None
    if None not in (new, expansion, churned, contraction):
        net_new = new + expansion - churned - contraction

    nrr_direct, nrr_indirect = nrr(starting, expansion, churned, contraction,
                                  ending, new)
    bm = burn_multiple(net_burn, net_new)
    rw = runway(cash, monthly_burn)

    lines = ["# ARR Waterfall — board-deck-creation", ""]

    if fatal:
        lines.append(f"**Cannot build the waterfall: {', '.join(fatal)} is missing. "
                     f"Reported as {TBD} per the no-invention rule.**")
        lines.append("")

    lines += [
        "## ARR Waterfall",
        "```",
        f"Starting ARR:      {money(starting):>14}",
        f"+ New ARR:         {money(new):>14}",
        f"+ Expansion ARR:   {money(expansion):>14}",
        f"- Churned ARR:     {money(churned):>14}",
        f"- Contraction ARR: {money(contraction):>14}",
        f"= Ending ARR:      {money(ending):>14}",
        "```",
        "",
    ]
    if missing_lines:
        lines.append(f"**Missing movement lines: {', '.join(missing_lines)}. "
                     f"Ending ARR reflects only the lines supplied — do not present "
                     f"it as final.**")
        lines.append("")

    lines += [
        "## Derived Metrics",
        f"- Net new ARR: {money(net_new)}",
        f"- NRR (direct): {pct(nrr_direct)}  —  {status_nrr(nrr_direct)}",
    ]
    # The cross-check form is only valid when every movement line is present;
    # an incomplete waterfall makes (Ending - New) overstate NRR.
    if nrr_indirect is not None and not missing_lines:
        lines.append(f"- NRR (cross-check, (Ending - New)/Starting): {pct(nrr_indirect)}")
    lines += [
        f"- Burn multiple (net burn / net new ARR): {ratio(bm)}",
        f"- Runway (cash / monthly burn): "
        + (f"{rw:.1f} months" if rw is not None else TBD),
        "",
    ]

    gaps = [k for k, v in (("starting ARR", starting), ("new ARR", new),
                           ("expansion ARR", expansion), ("churned ARR", churned),
                           ("contraction ARR", contraction), ("net burn", net_burn),
                           ("cash", cash), ("monthly burn", monthly_burn))
            if v is None]
    if gaps:
        lines += ["## Coverage List (copy into the deck's coverage list)",
                  "Missing inputs, reported as [TBD] — not estimated:"]
        lines += [f"- {g}" for g in gaps]
        lines.append("")
    else:
        lines.append("All required inputs supplied. No [TBD] placeholders.\n")

    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--starting", help="Starting ARR for the period")
    parser.add_argument("--new", dest="new", help="New ARR from new logos")
    parser.add_argument("--expansion", help="Expansion ARR (upsell/cross-sell)")
    parser.add_argument("--churned", help="Churned ARR (cancellations)")
    parser.add_argument("--contraction", help="Contraction ARR (downgrades) — required for NRR")
    parser.add_argument("--net-burn", help="Net burn for the period")
    parser.add_argument("--cash", help="Cash on hand")
    parser.add_argument("--monthly-burn", help="Monthly net burn")
    parser.add_argument("--all-from-json", help="JSON file with the same keys, minus the dashes")
    args = parser.parse_args(argv)

    if args.all_from_json:
        data = load_json(args.all_from_json)
        for key, attr in (("starting", "starting"), ("new", "new"),
                          ("expansion", "expansion"), ("churned", "churned"),
                          ("contraction", "contraction"), ("net_burn", "net_burn"),
                          ("cash", "cash"), ("monthly_burn", "monthly_burn")):
            if getattr(args, attr) is None and key in data:
                setattr(args, attr, data[key])

    print(render(args))


if __name__ == "__main__":
    main()
