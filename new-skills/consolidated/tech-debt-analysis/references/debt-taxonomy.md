# Technical Debt Taxonomy and Scoring

Consolidates the classification taxonomy, severity scoring, interest-rate math, and
inventory data model. This is the single source of truth for how debt items are
labelled — the `debt_categories.py` module in `scripts/` is the executable version of
the category table below.

## Primary categories and subcategories

### 1. Code debt
Issues at the code level that make software harder to understand, modify, or maintain.

- **Structural**: `large_function`, `high_complexity` (cyclomatic > 10), `deep_nesting`
  (> 4 levels), `too_many_parameters` (> 5), `large_class` (> 20 methods), `data_clumps`
- **Naming and documentation**: `poor_naming`, `missing_docstring`, `magic_numbers`,
  `commented_code`
- **Duplication and patterns**: `duplicate_code`, `copy_paste_programming`,
  `inconsistent_patterns` / `inconsistent_naming`
- **Error handling**: `empty_catch` / `empty_catch_blocks`, `broad_exception`,
  `generic_exceptions`, `no_error_handling`
- **Other code-level**: `unused_imports`, `missing_type_hints`, `missing_validation`,
  `logging_issue`, `global_variables`, `synchronous_ajax`, `css_debt`,
  `accessibility_issue`, `performance_issue`, `inefficient_algorithm`,
  `memory_leak_risk`, `syntax_error`

**Severity indicators**: critical = security vulnerabilities / syntax errors;
high = functions > 100 lines, complexity > 20; medium = 50-100 lines, complexity 10-20;
low = minor style issues.

**Detection**: AST parsing for structure (Python only in the scanner), regex pattern
matching otherwise, complexity metrics, duplicate block detection.

### 2. Architecture debt
High-level design decisions that limit flexibility, scalability, or maintainability.

- **Structural**: `monolithic_design`, `circular_dependencies`, `god_object`,
  `inappropriate_intimacy`, `large_file`
- **Layer violations**: `abstraction_inversion`, `leaky_abstractions`, `broken_hierarchy`
- **Scalability**: `performance_bottlenecks`, `resource_contention`, `single_point_failure`
- **Ecosystem**: `deprecated_api`, `configuration_debt`

**Impact**: cascading changes for simple modifications, brittle tests, slow onboarding.

### 3. Test debt
Inadequate coverage, quality, or infrastructure.

- **Coverage**: `low_coverage` (< 80% for critical paths), `missing_unit_tests`,
  `missing_integration_tests`, `missing_end_to_end_tests`
- **Quality**: `flaky_tests`, `slow_tests` (> 10 min unit suite), `brittle_tests`,
  `unclear_test_intent`
- **Infrastructure**: `manual_testing_only`, `missing_test_data`, `environment_dependencies`

**Priority lens**: critical-path coverage and regression risk in frequently changed code
beat coverage percentages alone.

### 4. Documentation debt
Missing, outdated, or poor-quality documentation.

- `missing_api_docs`, `outdated_api_docs`, `incomplete_examples`, `missing_comments`,
  `outdated_comments`, `redundant_comments`, `missing_architecture_docs`,
  `missing_deployment_docs`, `missing_onboarding_docs`

**Freshness**: stale > 6 months; outdated 3-6 months; current < 3 months.

### 5. Dependency debt
External libraries, frameworks, and system dependencies.

- **Version management**: `outdated_dependencies` / `outdated_dependency`,
  `vulnerable_dependencies`, `deprecated_dependencies`, `version_conflicts`
- **License and compliance**: `license_violations`, `license_unknown`, `compliance_risk`
- **Usage**: `unused_dependencies`, `oversized_dependencies`, `redundant_dependencies`,
  `missing_pinning`

**Risk axes**: security, legal, technical (breaking changes), maintenance.

### 6. Infrastructure debt
Operations, deployment, and infrastructure.

- **Deployment/CI-CD**: `manual_deployment`, `missing_pipeline`, `brittle_deployments`,
  `environment_drift`
- **Observability**: `missing_monitoring`, `inadequate_logging`, `missing_alerting`,
  `poor_observability`
- **Configuration**: `hardcoded_config`, `manual_configuration`, `secrets_in_code`,
  `inconsistent_environments`

## Severity scale

| Severity | Score | Meaning |
|---|---|---|
| Critical | 9-10 | Security vulnerabilities, production-breaking issues, legal/compliance violations, hard blockers for team productivity |
| High | 7-8 | Significant technical risk, major productivity impact, customer-visible quality issues, architecture limitations |
| Medium | 4-6 | Moderate productivity impact, code quality concerns, maintenance difficulties |
| Low | 1-3 | Style and convention issues, documentation gaps, cosmetic improvements |

## Impact dimensions

Score each item 1-10 on four dimensions:

- **Development velocity** — 1-2 negligible; 3-4 minor slowdown with workarounds;
  5-6 moderate, affects some features; 7-8 significant, affects most work;
  9-10 critical blocker.
- **Quality** — 1-2 no defect-rate impact; ...; 9-10 critical reliability problems.
- **Team productivity** — 1-2 no morale/efficiency impact; ...; 9-10 causing turnover.
- **Business** — 1-2 no customer impact; ...; 9-10 revenue-impacting.

## Effort estimation

T-shirt sizes: XS = 1-4 hours; S = 1-2 days; M = 3-5 days; L = 1-2 weeks; XL = 3+ weeks.

Complexity factors to weigh: technical difficulty, business risk if it goes wrong,
testing burden, team knowledge of the area, cross-team dependencies.

`debt_categories.py` carries the default (min, max) hour ranges per debt type; the
prioritizer uses the severity-scaled midpoint.

## Interest rate and cost of delay

```
Interest Rate   = Impact Score x Frequency of Encounter          (per sprint/month)
Cost of Delay   = Interest Rate x Time Until Fix x Team Size Multiplier
```

Worked example — legacy auth module with poor error handling:
impact 7, 15 encounters/sprint (3 developers x 5), team of 8, now in sprint 1, fix
planned for sprint 4:

```
Interest Rate = 7 x 15            = 105 points per sprint
Cost of Delay = 105 x 3 x 1.2     = 378 total cost points
```

The scripts implement this as `daily_cost x frequency_multiplier x team_impact_multiplier`
compounded by a per-type compound rate (architecture debt compounds fastest at ~10%/month,
TODO comments slowest at ~1%). Treat these as relative ranking numbers, not currency —
the prioritizer report prints cost of delay with a `$` sign, which is a unit mismatch
worth ignoring when presenting to stakeholders. Present it as "cost points" or convert
to developer-days explicitly.

## Inventory data structure

```json
{
  "id": "DEBT-2024-001",
  "type": "no_error_handling",
  "description": "Authentication error handling uses generic exceptions",
  "file_path": "src/auth/legacy_auth.py",
  "line_number": 45,
  "severity": "high",
  "category": "code_quality",
  "metadata": { "function_name": "authenticate" },
  "detected_date": "2024-01-15T10:30:00",
  "status": "identified"
}
```

### Status lifecycle

`identified` -> `analyzed` -> `prioritized` -> `planned` -> `in_progress` -> `review` ->
`done`, with `wont_fix` as a conscious exit at any point. `wont_fix` items should still
record who decided and why — an unrecorded "won't fix" becomes next quarter's
rediscovered debt.

## Classification rules

1. Pick the primary category first, then the specific subcategory.
2. Score severity from business and technical impact, not from how ugly the code looks.
3. Estimate effort with t-shirt sizing; refine after the first few items are actually fixed.
4. Tag impact dimensions so the dashboard can slice by them.
5. Keep terminology consistent across teams; review the taxonomy quarterly and prune
   unused categories.
6. Domain-specific debt types are fine to add — put them in `debt_categories.py` so both
   tools agree, and let unknown types fall through to `other` rather than guessing.

## Type vocabulary caveat

The scanner can only *detect* a subset of these types (structural code debt, TODO/FIXME,
empty catch, commented code, hardcoded paths, duplicates, syntax errors). The rest of the
taxonomy exists for hand-classified inventories — security review findings, coverage
reports, dependency audits, infrastructure checklists. Do not read an absence of
`vulnerable_dependencies` items in a scan as "no dependency debt"; it means the scanner
does not look for them. Run the dedicated tool (dependency audit, SAST, coverage report)
and merge its findings into the inventory.
