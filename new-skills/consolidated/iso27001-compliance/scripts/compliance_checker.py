#!/usr/bin/env python3
"""
ISO 27001/27002 Compliance Checker (ISO 27001:2022 Annex A, all 93 controls)

Verify control implementation status and generate compliance reports.
Supports gap analysis and remediation recommendations.

The checker never invents a control status. Controls with no supplied evidence are
reported as `not_assessed`, and the compliance percentage is computed only over
controls that were actually assessed and applicable.

Usage:
    # Emit a fill-in CSV of all 93 Annex A controls
    python compliance_checker.py --inventory --output controls.csv

    # Real assessment once you have evidence
    python compliance_checker.py --standard iso27001 --controls-file controls.csv \\
        --gap-analysis --output gaps.md

    # Restrict to specific domains: organizational, people, physical, technological
    python compliance_checker.py --standard iso27001 --controls-file controls.csv \\
        --domains technological
"""

import argparse
import csv
import json
import sys
from datetime import datetime
from typing import Dict, List, Any, Optional


# ISO 27001:2022 Annex A — all 93 controls across the 4 themes.
# `priority` is a LOCAL urgency heuristic for gap triage and audit scheduling; it is NOT a field
# defined by the standard. Adjust it to match your organization's risk treatment plan.
ISO27001_CONTROLS = {
    "organizational": {
        "name": "Organizational Controls",
        "controls": [
            {"id": "A.5.1", "name": "Policies for information security", "priority": "high"},
            {"id": "A.5.2", "name": "Information security roles and responsibilities", "priority": "high"},
            {"id": "A.5.3", "name": "Segregation of duties", "priority": "medium"},
            {"id": "A.5.4", "name": "Management responsibilities", "priority": "high"},
            {"id": "A.5.5", "name": "Contact with authorities", "priority": "medium"},
            {"id": "A.5.6", "name": "Contact with special interest groups", "priority": "low"},
            {"id": "A.5.7", "name": "Threat intelligence", "priority": "medium"},
            {"id": "A.5.8", "name": "Information security in project management", "priority": "medium"},
            {"id": "A.5.9", "name": "Inventory of information and other associated assets", "priority": "high"},
            {"id": "A.5.10", "name": "Acceptable use of information and other associated assets", "priority": "high"},
            {"id": "A.5.11", "name": "Return of assets", "priority": "medium"},
            {"id": "A.5.12", "name": "Classification of information", "priority": "high"},
            {"id": "A.5.13", "name": "Labelling of information", "priority": "medium"},
            {"id": "A.5.14", "name": "Transfer of information", "priority": "high"},
            {"id": "A.5.15", "name": "Access control", "priority": "high"},
            {"id": "A.5.16", "name": "Access rights", "priority": "high"},
            {"id": "A.5.17", "name": "Secure authentication", "priority": "high"},
            {"id": "A.5.18", "name": "Access to source code", "priority": "high"},
            {"id": "A.5.19", "name": "Information security in supplier relationships", "priority": "high"},
            {"id": "A.5.20", "name": "Addressing information security within supplier agreements", "priority": "high"},
            {"id": "A.5.21", "name": "Managing information security in the ICT supply chain", "priority": "medium"},
            {"id": "A.5.22", "name": "Monitoring, review and change management of supplier services", "priority": "high"},
            {"id": "A.5.23", "name": "Information security for use of cloud services", "priority": "high"},
            {"id": "A.5.24", "name": "Information security incident management planning and preparation", "priority": "high"},
            {"id": "A.5.25", "name": "Assessment and decision on information security events", "priority": "high"},
            {"id": "A.5.26", "name": "Response to information security incidents", "priority": "high"},
            {"id": "A.5.27", "name": "Learning from information security incidents", "priority": "medium"},
            {"id": "A.5.28", "name": "Collection of evidence", "priority": "medium"},
            {"id": "A.5.29", "name": "Information security during disruption", "priority": "high"},
            {"id": "A.5.30", "name": "ICT readiness for business continuity", "priority": "high"},
            {"id": "A.5.31", "name": "Legal, statutory, regulatory and contractual requirements", "priority": "high"},
            {"id": "A.5.32", "name": "Intellectual property rights", "priority": "medium"},
            {"id": "A.5.33", "name": "Protection of records", "priority": "medium"},
            {"id": "A.5.34", "name": "Privacy and protection of PII", "priority": "high"},
            {"id": "A.5.35", "name": "Independent review of information security", "priority": "medium"},
            {"id": "A.5.36", "name": "Compliance with policies, rules and standards for information security", "priority": "medium"},
            {"id": "A.5.37", "name": "Documented operating procedures", "priority": "medium"},
        ]
    },
    "people": {
        "name": "People Controls",
        "controls": [
            {"id": "A.6.1", "name": "Screening", "priority": "high"},
            {"id": "A.6.2", "name": "Terms and conditions of employment", "priority": "medium"},
            {"id": "A.6.3", "name": "Information security awareness, education and training", "priority": "high"},
            {"id": "A.6.4", "name": "Disciplinary process", "priority": "medium"},
            {"id": "A.6.5", "name": "Responsibilities after termination or change of employment", "priority": "high"},
            {"id": "A.6.6", "name": "Confidentiality or non-disclosure agreements", "priority": "high"},
            {"id": "A.6.7", "name": "Remote working", "priority": "high"},
            {"id": "A.6.8", "name": "Information security event reporting", "priority": "high"},
        ]
    },
    "physical": {
        "name": "Physical Controls",
        "controls": [
            {"id": "A.7.1", "name": "Physical security perimeters", "priority": "high"},
            {"id": "A.7.2", "name": "Physical entry", "priority": "high"},
            {"id": "A.7.3", "name": "Securing offices, rooms and facilities", "priority": "medium"},
            {"id": "A.7.4", "name": "Physical security monitoring", "priority": "medium"},
            {"id": "A.7.5", "name": "Protecting against physical and environmental threats", "priority": "medium"},
            {"id": "A.7.6", "name": "Working in secure areas", "priority": "medium"},
            {"id": "A.7.7", "name": "Clear desk and clear screen", "priority": "low"},
            {"id": "A.7.8", "name": "Equipment siting and protection", "priority": "medium"},
            {"id": "A.7.9", "name": "Security of assets off-premises", "priority": "medium"},
            {"id": "A.7.10", "name": "Storage media", "priority": "high"},
            {"id": "A.7.11", "name": "Supporting utilities", "priority": "medium"},
            {"id": "A.7.12", "name": "Cabling security", "priority": "low"},
            {"id": "A.7.13", "name": "Equipment maintenance", "priority": "low"},
            {"id": "A.7.14", "name": "Secure disposal or re-use of equipment", "priority": "high"},
        ]
    },
    "technological": {
        "name": "Technological Controls",
        "controls": [
            {"id": "A.8.1", "name": "User endpoint devices", "priority": "high"},
            {"id": "A.8.2", "name": "Privileged access rights", "priority": "critical"},
            {"id": "A.8.3", "name": "Information access restriction", "priority": "high"},
            {"id": "A.8.4", "name": "Access to source code", "priority": "high"},
            {"id": "A.8.5", "name": "Secure authentication", "priority": "critical"},
            {"id": "A.8.6", "name": "Capacity management", "priority": "low"},
            {"id": "A.8.7", "name": "Protection against malware", "priority": "critical"},
            {"id": "A.8.8", "name": "Management of technical vulnerabilities", "priority": "critical"},
            {"id": "A.8.9", "name": "Configuration management", "priority": "high"},
            {"id": "A.8.10", "name": "Information deletion", "priority": "high"},
            {"id": "A.8.11", "name": "Data masking", "priority": "medium"},
            {"id": "A.8.12", "name": "Data leakage prevention", "priority": "high"},
            {"id": "A.8.13", "name": "Information backup", "priority": "critical"},
            {"id": "A.8.14", "name": "Redundancy of information processing facilities", "priority": "high"},
            {"id": "A.8.15", "name": "Logging", "priority": "critical"},
            {"id": "A.8.16", "name": "Monitoring activities", "priority": "high"},
            {"id": "A.8.17", "name": "Clock synchronization", "priority": "low"},
            {"id": "A.8.18", "name": "Use of privileged utility programs", "priority": "medium"},
            {"id": "A.8.19", "name": "Installation of software on operational systems", "priority": "high"},
            {"id": "A.8.20", "name": "Networks security", "priority": "critical"},
            {"id": "A.8.21", "name": "Security of network services", "priority": "high"},
            {"id": "A.8.22", "name": "Segregation of networks", "priority": "high"},
            {"id": "A.8.23", "name": "Web filtering", "priority": "medium"},
            {"id": "A.8.24", "name": "Use of cryptography", "priority": "critical"},
            {"id": "A.8.25", "name": "Secure development life cycle", "priority": "high"},
            {"id": "A.8.26", "name": "Application security requirements", "priority": "high"},
            {"id": "A.8.27", "name": "Secure system architecture and engineering", "priority": "high"},
            {"id": "A.8.28", "name": "Secure coding", "priority": "high"},
            {"id": "A.8.29", "name": "Security testing in development and acceptance", "priority": "high"},
            {"id": "A.8.30", "name": "Outsourced development", "priority": "medium"},
            {"id": "A.8.31", "name": "Separation of development, test and production environments", "priority": "high"},
            {"id": "A.8.32", "name": "Change management", "priority": "high"},
            {"id": "A.8.33", "name": "Test information", "priority": "medium"},
            {"id": "A.8.34", "name": "Protection of information systems during audit testing", "priority": "medium"},
        ]
    },
}

# Remediation recommendations for the highest-priority controls.
# Controls without a specific entry fall back to the generic guidance below.
REMEDIATION_GUIDANCE = {
    "A.5.1": "Develop and publish an information security policy signed by management; review annually",
    "A.5.2": "Define a RACI matrix for security roles; appoint an Information Security Manager",
    "A.5.9": "Create an asset inventory with named owners and classification; review quarterly",
    "A.5.12": "Adopt an information classification scheme with handling rules per level",
    "A.5.15": "Document an access control policy plus provisioning/deprovisioning process",
    "A.5.16": "Implement role-based access; run quarterly access reviews and remove leavers",
    "A.5.19": "Build a supplier register with security due diligence before onboarding",
    "A.5.23": "Maintain an inventory of cloud services with an owner and shared-responsibility statement",
    "A.5.24": "Document the incident response plan, severity matrix, and escalation tree",
    "A.5.30": "Define ICT readiness requirements aligned to business continuity objectives",
    "A.5.34": "Map PII flows and assign a privacy owner; align to applicable privacy law (e.g. GDPR, HIPAA)",
    "A.6.3": "Implement an annual security awareness training program with phishing simulations",
    "A.6.7": "Establish a remote working policy with technical controls (VPN, endpoint protection)",
    "A.6.8": "Publish a simple, monitored channel for staff to report suspected security events",
    "A.8.2": "Implement privileged access management: named admin accounts, MFA, activity logging",
    "A.8.5": "Deploy MFA for all user and admin accounts; enforce a strong password policy",
    "A.8.7": "Deploy endpoint protection on all devices with central management and auto-updates",
    "A.8.8": "Implement scheduled vulnerability scanning with severity-based remediation SLAs",
    "A.8.10": "Define and execute secure data-deletion procedures for media and systems",
    "A.8.12": "Deploy DLP controls on email, endpoint, and cloud egress channels",
    "A.8.13": "Configure automated backups with encryption, offsite copies, and restore tests",
    "A.8.15": "Deploy centralized logging (SIEM) with retention per policy and access controls on logs",
    "A.8.20": "Implement firewall, IDS/IPS, and network monitoring; segment the network",
    "A.8.24": "Enforce TLS 1.2+ in transit and strong encryption at rest; manage keys securely",
    "A.8.25": "Integrate security gates into the SDLC (peer review, SAST, dependency scanning)",
    "A.8.32": "Formalize change management with approval, testing, and rollback plans",
}

# Valid statuses. `not_assessed` means no evidence was supplied for the control; it is deliberately
# distinct from `not_implemented`, which is a KNOWN gap. Fabricating an implementation status would
# be worse than reporting no data, so we never do it.
VALID_STATUSES = ("implemented", "partial", "not_implemented", "not_applicable", "not_assessed")


def get_control_status(control_id: str, controls_data: Optional[Dict] = None) -> str:
    """Get implementation status for a control.

    Never fabricates a status. If no evidence was supplied for the control, returns
    `not_assessed`, so the report exposes a coverage gap instead of inventing a result.
    """
    if controls_data and control_id in controls_data:
        return controls_data[control_id]
    return "not_assessed"


def load_controls_from_csv(filepath: str) -> Dict[str, str]:
    """Load control status from CSV file.

    Expected header: control_id,name,status  (id works as an alias for control_id).
    Valid status values: implemented, partial, not_implemented, not_applicable, not_assessed.
    A row with no status column is recorded as not_assessed, not assumed implemented.
    """
    controls = {}
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                control_id = row.get("control_id", row.get("id", ""))
                status = (row.get("status") or "not_assessed").strip().lower()
                if control_id:
                    controls[control_id] = status
    except FileNotFoundError:
        print(f"Error: Controls file not found: {filepath}", file=sys.stderr)
        sys.exit(1)
    return controls


def emit_inventory(filepath: Optional[str]) -> None:
    """Write a CSV inventory of all Annex A controls to fill in as a status file."""
    lines = ["control_id,name,priority,status"]
    for domain in ISO27001_CONTROLS.values():
        for control in domain["controls"]:
            lines.append(f"{control['id']},\"{control['name']}\",{control['priority']},not_assessed")
    content = "\n".join(lines) + "\n"
    if filepath:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"Control inventory written to {filepath} — fill in the status column and "
              f"pass it back with --controls-file", file=sys.stderr)
    else:
        print(content)


def check_compliance(
    standard: str,
    controls_data: Optional[Dict] = None,
    domains: Optional[List[str]] = None
) -> Dict[str, Any]:
    """Check compliance against standard controls.

    `iso27001` and `iso27002` share the same Annex A control set (ISO 27002 is the
    implementation guidance for the ISO 27001 Annex A controls), so both are accepted
    and scored identically.
    """
    if standard not in ["iso27001", "iso27002"]:
        print(f"Error: Unsupported standard: {standard}. "
              f"Use iso27001 or iso27002. For HIPAA, map your controls to Annex A "
              f"and supply the status via --controls-file.", file=sys.stderr)
        sys.exit(1)

    results = {
        "standard": standard,
        "timestamp": datetime.now().isoformat(),
        "evidence_supplied": controls_data is not None,
        "domains": {},
        "summary": {
            "total_controls": 0,
            "implemented": 0,
            "partial": 0,
            "not_implemented": 0,
            "not_applicable": 0,
            "not_assessed": 0,
        },
        "findings": [],
    }

    for domain_key, domain_data in ISO27001_CONTROLS.items():
        if domains and domain_key not in domains:
            continue

        domain_results = {
            "name": domain_data["name"],
            "controls": [],
            "implemented": 0,
            "partial": 0,
            "not_implemented": 0,
            "not_applicable": 0,
            "not_assessed": 0,
        }

        for control in domain_data["controls"]:
            status = get_control_status(control["id"], controls_data)
            if status not in VALID_STATUSES:
                print(f"Warning: unrecognized status '{status}' for {control['id']}; "
                      f"treating as not_assessed", file=sys.stderr)
                status = "not_assessed"

            control_result = {
                "id": control["id"],
                "name": control["name"],
                "priority": control["priority"],
                "status": status,
            }

            domain_results["controls"].append(control_result)
            results["summary"]["total_controls"] += 1

            for bucket in (results["summary"], domain_results):
                if status in bucket:
                    bucket[status] += 1

            # Only a KNOWN gap is a finding. Unassessed controls are a coverage gap,
            # not evidence of non-compliance.
            if status in ("not_implemented", "partial") and control["priority"] in ("critical", "high"):
                results["findings"].append({
                    "control_id": control["id"],
                    "control_name": control["name"],
                    "priority": control["priority"],
                    "status": status,
                    "remediation": REMEDIATION_GUIDANCE.get(
                        control["id"],
                        "Implement control per ISO 27001 requirements"
                    ),
                })

        results["domains"][domain_key] = domain_results

    # Compliance is scored only over controls that were actually assessed and applicable.
    # Reporting a percentage that silently includes unassessed controls would overstate
    # compliance just because the organization hasn't looked yet.
    s = results["summary"]
    assessed = s["total_controls"] - s["not_assessed"] - s["not_applicable"]
    results["summary"]["assessed_controls"] = assessed
    results["summary"]["coverage_percentage"] = round(
        (assessed / s["total_controls"]) * 100, 1
    ) if s["total_controls"] > 0 else 0
    results["summary"]["compliance_percentage"] = round(
        ((s["implemented"] + s["partial"] * 0.5) / assessed) * 100, 1
    ) if assessed > 0 else 0

    return results


def generate_gap_analysis(results: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Generate gap analysis with prioritized recommendations."""
    gaps = []

    for finding in results["findings"]:
        gap = {
            "control_id": finding["control_id"],
            "control_name": finding["control_name"],
            "current_status": finding["status"],
            "priority": finding["priority"],
            "remediation": finding["remediation"],
            "effort": "high" if finding["priority"] == "critical" else "medium",
            "timeline": "30 days" if finding["priority"] == "critical" else "90 days",
        }
        gaps.append(gap)

    # Sort by priority
    priority_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    gaps.sort(key=lambda x: priority_order.get(x["priority"], 99))

    return gaps


def format_output(
    results: Dict[str, Any],
    gap_analysis: bool,
    output_format: str
) -> str:
    """Format compliance results for output."""
    if output_format == "json":
        if gap_analysis:
            results["gap_analysis"] = generate_gap_analysis(results)
        return json.dumps(results, indent=2)

    # Markdown format
    lines = [
        f"# {results['standard'].upper()} Compliance Report",
        f"",
        f"**Generated:** {results['timestamp']}",
        f"",
    ]

    if not results["evidence_supplied"]:
        lines.extend([
            f"> **WARNING — no evidence supplied.** No `--controls-file` was given, so every",
            f"> control is reported as *not assessed*. This report is a control inventory,",
            f"> **not** a compliance result. Run `--inventory` to generate a fill-in CSV, then",
            f"> re-run with `--controls-file`.",
            f"",
        ])

    lines.extend([
        f"## Summary",
        f"",
        f"| Metric | Value |",
        f"|--------|-------|",
        f"| Total Controls | {results['summary']['total_controls']} |",
        f"| Controls Assessed | {results['summary']['assessed_controls']} |",
        f"| Implemented | {results['summary']['implemented']} |",
        f"| Partial | {results['summary']['partial']} |",
        f"| Not Implemented | {results['summary']['not_implemented']} |",
        f"| Not Applicable | {results['summary']['not_applicable']} |",
        f"| Not Assessed | {results['summary']['not_assessed']} |",
        f"| Coverage | {results['summary']['coverage_percentage']}% of controls assessed |",
        f"| **Compliance** | **{results['summary']['compliance_percentage']}%** of assessed controls |",
        f"",
    ])

    # Domain breakdown
    lines.extend([
        f"## Compliance by Domain",
        f"",
        f"| Domain | Implemented | Partial | Not Impl | N/A | Unassessed | Score |",
        f"|--------|-------------|---------|----------|-----|------------|-------|",
    ])

    for domain_key, domain_data in results["domains"].items():
        total = len(domain_data["controls"])
        assessed = total - domain_data["not_assessed"] - domain_data["not_applicable"]
        score = round(
            ((domain_data["implemented"] + domain_data["partial"] * 0.5) / assessed) * 100
        ) if assessed > 0 else 0
        lines.append(
            f"| {domain_data['name']} | {domain_data['implemented']} | "
            f"{domain_data['partial']} | {domain_data['not_implemented']} | "
            f"{domain_data['not_applicable']} | {domain_data['not_assessed']} | {score}% |"
        )

    # Findings
    if results["findings"]:
        lines.extend([
            f"",
            f"## Priority Findings",
            f"",
            f"| Control | Name | Priority | Status |",
            f"|---------|------|----------|--------|",
        ])
        for finding in results["findings"][:15]:  # Top 15
            lines.append(
                f"| {finding['control_id']} | {finding['control_name']} | "
                f"{finding['priority'].capitalize()} | {finding['status'].replace('_', ' ').capitalize()} |"
            )

    # Gap analysis
    if gap_analysis:
        gaps = generate_gap_analysis(results)
        lines.extend([
            f"",
            f"## Gap Analysis & Remediation",
            f"",
        ])
        for gap in gaps[:10]:  # Top 10 gaps
            lines.extend([
                f"### {gap['control_id']}: {gap['control_name']}",
                f"",
                f"- **Priority:** {gap['priority'].capitalize()}",
                f"- **Current Status:** {gap['current_status'].replace('_', ' ').capitalize()}",
                f"- **Remediation:** {gap['remediation']}",
                f"- **Timeline:** {gap['timeline']}",
                f"",
            ])

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="ISO 27001/27002 Compliance Checker (ISO 27001:2022 Annex A, 93 controls)"
    )
    parser.add_argument(
        "--standard", "-s",
        choices=["iso27001", "iso27002"],
        help="Compliance standard to check. ISO 27001 and ISO 27002 share the Annex A "
             "control set and are scored identically. For HIPAA or other frameworks, "
             "map your controls to Annex A and supply status via --controls-file."
    )
    parser.add_argument(
        "--controls-file", "-c",
        help="CSV file with current control implementation status "
             "(header: control_id,name,status)"
    )
    parser.add_argument(
        "--inventory",
        action="store_true",
        help="Emit a CSV inventory of all 93 Annex A controls to fill in and pass back "
             "via --controls-file. Use with --output to write to a file."
    )
    parser.add_argument(
        "--gap-analysis", "-g",
        action="store_true",
        help="Include gap analysis with remediation recommendations"
    )
    parser.add_argument(
        "--domains", "-d",
        help="Comma-separated list of domains to check (organizational,people,physical,technological)"
    )
    parser.add_argument(
        "--output", "-o",
        help="Output file path (default: stdout)"
    )
    parser.add_argument(
        "--format", "-f",
        choices=["json", "markdown"],
        default="markdown",
        help="Output format (default: markdown)"
    )

    args = parser.parse_args()

    if args.inventory:
        emit_inventory(args.output)
        return

    if not args.standard:
        parser.error("--standard is required unless --inventory is used")

    # Load control status if provided
    controls_data = None
    if args.controls_file:
        controls_data = load_controls_from_csv(args.controls_file)

    # Parse domains
    domains = None
    if args.domains:
        domains = [d.strip().lower().replace("-", "_") for d in args.domains.split(",")]

    # Check compliance
    results = check_compliance(args.standard, controls_data, domains)

    # Format output
    output = format_output(results, args.gap_analysis, args.format)

    # Write output
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output)
        print(f"Report saved to: {args.output}", file=sys.stderr)
    else:
        print(output)


if __name__ == "__main__":
    main()
