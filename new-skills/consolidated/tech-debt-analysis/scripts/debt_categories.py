#!/usr/bin/env python3
"""
Shared classification and effort tables for the tech-debt tooling.

Both debt_prioritizer.py and debt_dashboard.py import this module so that a debt
type maps to the same category and the same effort estimate everywhere. Before this
module existed, the two scripts carried separate copies of the mapping table that had
drifted apart -- e.g. `sql_injection_risk` classified as "security" by the dashboard
but fell through to "other" in the prioritizer, and `outdated_dependency` was
recognized by neither script.

Run the tools as `python3 scripts/debt_prioritizer.py ...` from the parent of this
directory so that `scripts/` is on sys.path.
"""

from typing import Dict, Tuple

# debt type -> high-level category
DEBT_CATEGORIES: Dict[str, str] = {
    # code_quality: structural / readability / correctness issues at the code level
    "code_quality": [
        "large_function", "high_complexity", "duplicate_code", "long_line",
        "too_many_parameters", "large_class", "deep_nesting",
        "empty_catch", "empty_catch_blocks", "print_debug",
        "hardcoded_paths", "hardcoded_values", "magic_numbers",
        "global_variables", "synchronous_ajax", "no_error_handling",
        "inefficient_algorithm", "memory_leak_risk", "syntax_error",
        # types used by the shipped sample/historical inventories
        "broad_exception", "inconsistent_naming", "unused_imports",
        "missing_type_hints", "missing_validation", "logging_issue",
        "css_debt", "performance_issue", "accessibility_issue",
    ],
    # architecture: design-level decisions that limit scalability or maintainability
    "architecture": [
        "architecture_debt", "large_file", "monolithic_design",
        "circular_dependencies", "god_object", "deprecated_api",
        "configuration_debt",
    ],
    # security: vulnerabilities and exposed secrets
    "security": [
        "security_risk", "hardcoded_secrets", "sql_injection_risk",
    ],
    # testing: missing or low-quality test coverage
    "testing": [
        "test_debt", "missing_tests", "low_coverage",
    ],
    # maintenance: noise that should be cleaned up opportunistically
    "maintenance": [
        "todo_comment", "commented_code",
    ],
    # dependencies: third-party packages and versions
    "dependencies": [
        "dependency_debt", "outdated_packages", "outdated_dependency",
    ],
    # infrastructure: deployment, observability, configuration
    "infrastructure": [
        "deployment_debt", "monitoring_gaps",
    ],
    # documentation: missing or stale docs and docstrings
    "documentation": [
        "missing_docstring", "outdated_docs",
    ],
}

# Default effort range in hours (min, max) per debt type. The prioritizer uses the
# midpoint scaled by severity; the dashboard uses the severity-scaled midpoint too.
BASE_EFFORTS: Dict[str, Tuple[float, float]] = {
    "todo_comment": (1, 2),
    "missing_docstring": (1, 4),
    "commented_code": (1, 4),
    "long_line": (0.5, 1),
    "magic_numbers": (0.5, 2),
    "large_function": (4, 16),
    "high_complexity": (8, 32),
    "duplicate_code": (6, 24),
    "large_file": (16, 64),
    "large_class": (8, 32),
    "deep_nesting": (4, 16),
    "too_many_parameters": (2, 8),
    "empty_catch": (2, 8),
    "empty_catch_blocks": (2, 8),
    "no_error_handling": (4, 16),
    "syntax_error": (2, 8),
    "security_risk": (4, 40),
    "sql_injection_risk": (4, 40),
    "hardcoded_secrets": (2, 8),
    "hardcoded_values": (2, 8),
    "hardcoded_paths": (2, 8),
    "architecture_debt": (40, 160),
    "test_debt": (8, 40),
    "dependency_debt": (4, 24),
    "outdated_dependency": (4, 24),
    "inefficient_algorithm": (4, 24),
    "memory_leak_risk": (4, 24),
    "global_variables": (2, 8),
    "synchronous_ajax": (2, 8),
    "print_debug": (0.5, 2),
}

SEVERITY_MULTIPLIERS: Dict[str, float] = {
    "low": 0.5,
    "medium": 1.0,
    "high": 1.5,
    "critical": 2.0,
}

DEFAULT_EFFORT: Tuple[float, float] = (4, 16)


def categorize_debt_item(item) -> str:
    """Map a debt item (dict with a ``type`` key) to its high-level category."""
    debt_type = item.get("type", "unknown") if isinstance(item, dict) else "unknown"
    for category, types in DEBT_CATEGORIES.items():
        if debt_type in types:
            return category
    return "other"


def base_effort_range(debt_type: str) -> Tuple[float, float]:
    """Return the (min, max) base effort hours for a debt type."""
    return BASE_EFFORTS.get(debt_type, DEFAULT_EFFORT)


def estimate_item_effort(item) -> float:
    """Severity-scaled midpoint effort estimate in hours for one debt item."""
    debt_type = item.get("type", "unknown") if isinstance(item, dict) else "unknown"
    severity = item.get("severity", "medium") if isinstance(item, dict) else "medium"
    low, high = base_effort_range(debt_type)
    midpoint = (low + high) / 2
    return midpoint * SEVERITY_MULTIPLIERS.get(severity, 1.0)
