---
name: test-authoring
description: "Write, generate, and critique tests and practice TDD. Covers red-green-refactor cycles, generating test cases and fixtures from specs or source code, analyzing coverage gaps (LCOV/JSON/XML), reviewing test quality, framework adapters (Jest, Vitest, Pytest, JUnit, Mocha), property-based and mutation testing. Use when the user asks to write tests, generate test cases or mocks/fixtures, improve or analyze test coverage, review test quality, convert tests between frameworks, or mentions TDD, Jest, pytest, JUnit, Vitest, or Mocha."
version: 2.0.0
metadata:
  family: test-authoring
  domain: engineering
  consolidated_from:
    - tdd-guide
  source_version: 1.0.0
---

# Test Authoring (TDD, Test Generation, Coverage & Quality)

Comprehensive test-authoring skill: test-driven development cycles, generating tests and fixtures
from specs or source, coverage-gap analysis, test-quality review, and framework translation across
Jest, Vitest, Pytest, JUnit, and Mocha.

> **Consolidation note.** This skill consolidates `tdd-guide`. Its guidance, examples, and
> reference material are preserved here and self-contained. The bundled Python modules are copied
> into `scripts/`. Section **"Verified tooling API"** documents their real interfaces — it
> supersedes the CLI-style commands printed in the original member's docs, which were inaccurate
> (see **"Corrections made"**).

---

## When to use

Use this skill when the user wants to:

- Practice TDD on a new feature (write the failing test first, then implement, then refactor).
- Generate unit tests from a spec, user story, API contract, or existing source code.
- Generate test fixtures, mock data, or boundary/edge-case values.
- Analyze a coverage report (LCOV, JSON, XML, Cobertura) and prioritize gaps.
- Review the *quality* of existing tests (isolation, assertions, naming, smells).
- Translate tests between frameworks (e.g. Jest -> Pytest), or scaffold framework boilerplate.
- Apply advanced techniques: property-based testing, mutation testing, CI coverage gates.

**Do NOT use for:** E2E browser testing (Playwright/Cypress/Selenium), load/performance testing
(k6/JMeter/Locust), or security scanning (ZAP/Burp). Those need different skills/tools.

---

## Modes / frameworks

Each mode is a named approach credited to its source member. Modes 1-4 are the daily workflows;
modes 5-6 are advanced quality techniques.

### Mode 1 — Spec-First TDD *(from tdd-guide: Spec-First Workflow)*

TDD driven by a written spec. The strongest mode when a spec exists or can be written.

1. Write/receive a spec at `specs/<feature>.md`, with **numbered** acceptance criteria.
2. Extract acceptance criteria -> each criterion maps to one or more test cases.
3. **RED**: write one failing test per criterion.
4. **GREEN**: implement minimal code to satisfy each test, in order.
5. **REFACTOR**: clean up while all tests stay green.

Traceability convention: reference the criterion number in each test
(`# AC-3: Account locks after 5 failed attempts`).

```
project/
├── specs/
│   ├── user-auth.md          # Feature spec with numbered acceptance criteria
│   └── payment-processing.md
├── tests/
│   ├── test_user_auth.py     # Tests derived from specs/user-auth.md
│   └── test_payments.py
└── src/
```

| Spec criterion | Test case |
|---------------|-----------|
| "User can log in with valid credentials" | `test_login_valid_credentials_returns_token` |
| "Invalid password returns 401" | `test_login_invalid_password_returns_401` |
| "Account locks after 5 failed attempts" | `test_login_locks_after_five_failures` |

### Mode 2 — Generate Tests from Code/Requirements *(from tdd-guide: Generate Tests from Code)*

For existing source or a requirements list with no formal spec. Provide source code and target
framework; the generator emits stubs covering happy path, error cases, and edge cases. See
**Verified tooling API** below for the exact call.

### Mode 3 — Coverage-Gap Analysis *(from tdd-guide: Analyze Coverage Gaps)*

Parse a coverage report, score against a threshold, and prioritize gaps P0/P1/P2, then generate
missing tests for the highest-priority gaps first.

### Mode 4 — Test-Quality Review *(from tdd-guide: Review Test Quality, HOW_TO_USE Example 3)*

Critique existing tests for assertion roulette, weak assertions, poor isolation, and naming.
Outputs a quality score plus concrete refactoring. This mode is *not* about coverage — a test can
execute code and assert nothing meaningful.

### Mode 5 — Property-Based Testing *(from tdd-guide: Property-Based Testing)*

Generate random inputs to verify invariants instead of hand-picked examples. Use when the input
space is large and the behavior is expressible as a property (roundtrips, commutativity,
idempotency, sorting, parsing). Python: Hypothesis. TypeScript: fast-check.

```python
from hypothesis import given, strategies as st

@given(st.text())
def test_roundtrip_serialization(data):
    """Serialization followed by deserialization returns the original."""
    assert deserialize(serialize(data)) == data
```

```typescript
import fc from "fast-check";

test("encode/decode roundtrip", () => {
  fc.assert(fc.property(fc.string(), (input) => {
    expect(decode(encode(input))).toBe(input);
  }));
});
```

| Use property-based | Example |
|-------------------|---------|
| Data transformations | Serialize/deserialize roundtrips |
| Mathematical properties | Commutativity, associativity, idempotency |
| Encoding/decoding | Base64, URL encoding, compression |
| Sorting and filtering | Output is sorted, length preserved |
| Parser correctness | Valid input always parses without error |

### Mode 6 — Mutation Testing *(from tdd-guide: Mutation Testing)*

Modifies production code into "mutants" and checks whether tests catch them. A surviving mutant
means a test gap that coverage percentage cannot reveal. Use on critical paths even when coverage
is already high.

| Language | Tool | Command |
|----------|------|---------|
| TypeScript/JavaScript | **Stryker** | `npx stryker run` |
| Python | **mutmut** | `mutmut run --paths-to-mutate=src/` |
| Java | **PIT** | `mvn org.pitest:pitest-maven:mutationCoverage` |

---

## Conflict resolutions (explicit decision rules)

Resolutions of tensions found across the source member's files. Each is labeled
**high/medium/low** confidence.

### R1 — Coverage thresholds: one number vs. tiered targets *(high)*

The source documents both "80%" as *the* threshold and a tiered table. Both are conditionally true;
the tiered table is the operative rule.

| Metric | Target | Rationale |
|------|--------|-----------|
| Line coverage | 80%+ | Baseline for most projects |
| Branch coverage | 70%+ | More meaningful than line; harder to reach, so the floor is lower |
| Function coverage | 90%+ | Public APIs should be exercised |

**Critical-path rule** — authentication, payment processing, and data validation require **100%**
coverage, and all error-handler paths must be tested. The general 80% baseline never relaxes these.

**Rule:** use the tiered table; apply 100% to critical paths. Branch coverage being lower than line
coverage is intentional, not an inconsistency.

### R2 — Coverage vs. mutation score: which proves tests are good *(high)*

Coverage says a line *executed*; it does not say the test *verified* anything.

**Rule:** coverage is necessary but not sufficient. On critical paths require **both** 100% coverage
**and >=85% mutation score**. Elsewhere, treat mutation score as the stronger signal when available.
This is why Mode 4 (quality review) and Mode 6 (mutation) exist alongside Mode 3 (coverage).

### R3 — Test naming: `should_..._when_...` vs. `test_...` *(high)*

The source gives both styles in different examples. The difference is a framework constraint, not a
style preference.

- **Pytest requires a `test_` prefix** — `python_functions = test_*` in the runner config means
  anything else is never collected. Use descriptive `test_<behavior>`, e.g.
  `test_login_invalid_password_returns_401`.
- **Jest / Vitest** put the specification phrasing inside `it('should ... when ...')`, with the
  function name free-form.
- **JUnit 5** puts it in `@DisplayName("should add two positive numbers")`.

**Rule:** in Python the `test_` prefix is mandatory; carry the specification phrasing in the
docstring. In JS/TS and Java, carry it in `it()`/`@DisplayName`. Never drop the spec phrasing —
tests are documentation.

### R4 — "One assertion per test" vs. examples with 2-3 assertions *(medium)*

The source states one assertion per test as an ideal, yet its own config default is
`max_assertions_per_test: 3` and its Jest example uses two assertions in one test.

**Rule:** **one *logical* assertion** per test is the design target; **<=3 raw assertions** is the
practical gate. Checking one outcome often needs 2-3 raw assertions (e.g. `items.length === 1` *and*
`items[0].id === "sku-1"` verifies one outcome: "the item was added"). If you are asserting two
different behaviors, split the test. Five assertions in one test (assertion roulette) is always a
defect.

### R5 — Per-test speed vs. suite-level timing *(high)*

Not a conflict — different scopes.

**Rule:** unit tests <100ms each, no I/O, external dependencies mocked, in-memory databases for
integration. Suite-level alert threshold is >5 minutes total; flaky-test count must be 0.

### R6 — Language/framework support claims: what the tooling actually covers *(high)*

The source claims broad support in prose while its own Limitations section narrows it, and it ships
a Go example despite no Go adapter.

**Rule — verified against the bundled modules:**

| Capability | Actual coverage |
|------|--------|
| Test **generation** (`TestGenerator`) | Jest, Vitest, Pytest, JUnit, Mocha (5) |
| Framework **adaptation** — imports/boilerplate (`FrameworkAdapter`) | the 5 above **plus** unittest, TestNG, Jasmine (8) |
| Languages | TypeScript, JavaScript, Python, Java |
| Coverage formats | LCOV, JSON, XML, Cobertura |
| **Go** | **No tool support.** The table-driven Go pattern below is valid *manual* guidance only — the generator cannot emit it. |

```go
// cart_test.go — manual pattern; NOT supported by the generator
func TestApplyDiscount(t *testing.T) {
    tests := []struct {
        name     string
        subtotal float64
        want     float64
    }{
        {"no discount below threshold", 50.0, 0.0},
        {"5 percent tier", 100.0, 5.0},
        {"10 percent tier", 250.0, 25.0},
        {"zero subtotal", 0.0, 0.0},
    }
    for _, tt := range tests {
        t.Run(tt.name, func(t *testing.T) {
            if got := ApplyDiscount(tt.subtotal); got != tt.want {
                t.Errorf("ApplyDiscount(%v) = %v, want %v", tt.subtotal, got, tt.want)
            }
        })
    }
}
```

---

## Step-by-step procedure

Pick the mode matching the request.

### A. TDD a new feature (Mode 1)

1. Confirm the requirement; if it is a user story, extract its acceptance criteria.
2. Number the criteria and write them down (spec file or scratch note).
3. **RED** — write one test for the first criterion. Run it. Confirm it fails **for the right
   reason** (assertion failure, not import/syntax error). A test failing with `NameError: name 'X'
   is not defined` is a correct RED for a not-yet-written feature.
4. **GREEN** — write the minimal code that passes the test. Duplication is temporarily acceptable;
   do not engineer ahead.
5. **REFACTOR** — improve structure with tests green; run tests after each small change.
6. Commit after each successful GREEN. Repeat per criterion, one cycle at a time.

### B. Generate tests from source/requirements (Mode 2)

1. Collect source code (file path or pasted) and the target framework.
2. Decide coverage scope: happy path, error cases, edge/boundary cases.
3. Invoke `TestGenerator` (see **Verified tooling API**).
4. Review the emitted stubs: fill TODOs, strengthen assertions, verify they encode real behavior.
5. **Validate:** tests run, compile in the target framework, and cover happy path + errors + edges.

### C. Analyze coverage gaps (Mode 3)

1. Produce a report from the runner: `npm test -- --coverage`, `pytest --cov=src --cov-report=xml`,
   or `mvn jacoco:report`.
2. Parse it with `CoverageAnalyzer` and score against the threshold.
3. Triage gaps P0 (uncovered error paths, critical logic) -> P1 (core branches) ->
   P2 (utilities/helpers). Attack P0 first.
4. Generate missing tests for the top gaps (Mode 2).
5. **Validate:** coverage meets the tiered targets from R1, not just a bare 80%.

### D. Review test quality (Mode 4)

1. Read the test code including setup/teardown and helpers.
2. Score isolation (shared mutable state? order dependence?), assertion quality (truthy checks vs.
   precise values), naming, and focus (assertions per test).
3. Report smells by severity: assertion roulette, weak assertions, poor isolation, missing names.
4. Provide the refactored version, one logical assertion per test, with fixtures for external state.

---

## Verified tooling API

> **IMPORTANT — read before invoking any bundled script.**
>
> The eight Python modules in `scripts/` are **libraries, not CLI programs**. They contain **no
> `argparse` and no `__main__` block**, so commands like
> `python scripts/test_generator.py --input source.py --framework pytest` (as printed in the
> original member's docs) run, exit 0, print nothing, and write no files. Every invocation below
> has been executed and confirmed working. All modules live in `scripts/`; add it to `sys.path`.

```python
import sys
sys.path.insert(0, "scripts")   # relative to this skill's directory
```

### test_generator.py — `TestGenerator`

```python
from test_generator import TestGenerator, TestFramework, TestType

gen = TestGenerator(TestFramework.PYTEST, "python")   # or JEST/VITEST/JUNIT/MOCHA

requirements = {
    "user_stories": [
        {
            "description": "Calculate discounted price for valid inputs",
            "action": "calculate_discount",
            "given": ["Price is 100", "Discount is 20%"],
            "when": "Discount is calculated",
            "then": "Return 80.00",
            "error_conditions": [
                {"condition": "negative_price",
                 "description": "Price is negative", "error_type": "ValueError"}
            ],
            "edge_cases": [{"scenario": "zero_discount", "description": "Discount is 0%"}],
        }
    ],
    "acceptance_criteria": [],
    "api_specs": [],
}
cases = gen.generate_from_requirements(requirements, TestType.UNIT)
# -> 5 cases: should_calculate_discount_successfully, should_handle_negative_price,
#             should_handle_invalid_discount, should_handle_zero_discount,
#             should_handle_full_discount

print(gen.generate_test_stub(cases[0]))    # one AAA-pattern stub
print(gen.generate_test_file("math_utils", cases))   # a full test file
print(gen.suggest_missing_scenarios(["test_add"], code_analysis))
```

Notes: `user_stories` entries use `description`/`action`/`given`/`when`/`then`/`error_conditions`/
`edge_cases` (see `assets/sample_input_python.json`). A story yields one case per error condition
and edge case plus the happy path.

### coverage_analyzer.py — `CoverageAnalyzer`

```python
from coverage_analyzer import CoverageAnalyzer, CoverageFormat

an = CoverageAnalyzer()
report = open("coverage/lcov.info").read()
fmt = an.detect_format(report)            # "lcov" | "json" | "xml" | "cobertura"
an.parse_coverage_report(report, fmt)     # or pass CoverageFormat.LCOV explicitly

summary = an.calculate_summary()
# {'line_coverage': 100.0, 'branch_coverage': 100.0, 'function_coverage': 100.0,
#  'total_lines': 20, 'covered_lines': 20, ...}

gaps = an.identify_gaps(80)               # list of gaps below threshold
recs  = an.generate_recommendations()     # prioritized P0/P1/P2 recommendations
```

### tdd_workflow.py — `TDDWorkflow`

```python
from tdd_workflow import TDDWorkflow, TDDPhase

wf = TDDWorkflow()
wf.start_cycle("Email must contain @ and valid domain")

guidance = wf.get_phase_guidance(TDDPhase.RED)
# {'phase', 'goal', 'steps', 'common_mistakes', 'tips'}

result = wf.validate_red_phase(
    test_code="def test_valid_email(): assert validate('a@b.com')",
    test_result={"passed": False, "error": "AssertionError"},
)
# {'phase_complete': False, 'current_phase': 'RED', 'validations': [...]}

wf.validate_green_phase(implementation_code, test_result)
wf.validate_refactor_phase(original_code, refactored_code, test_result)
print(wf.generate_workflow_summary())     # markdown phase/state report
```

`test_result` is a dict with at least `passed` (bool) and optionally `error`.

### fixture_generator.py — `FixtureGenerator`

```python
from fixture_generator import FixtureGenerator

fg = FixtureGenerator(seed=42)   # seed => reproducible fixtures

fg.generate_boundary_values("int", {"min": 1, "max": 100})
# -> [1, 2, 99, 100]

fg.generate_boundary_values("email")
# -> ['valid@example.com', 'user.name+tag@example.co.uk', 'invalid', '@example.com',
#     'user@', 'user@.com', '']
```

**`data_type` vocabulary is exactly:** `int`, `string`, `array`, `date`, `email`, `url`. Anything
else (e.g. `"integer"`) silently returns `[]`.

```python
# Schema is a FLAT dict: {field_name: {type, ...}}  -- NOT {"fields": [...]}
schema = {
    "id":    {"type": "string"},
    "email": {"type": "email"},
    "age":   {"type": "int", "min": 18, "max": 100},
    "role":  {"type": "string", "options": ["admin", "user", "guest"]},
}
fg.generate_mock_data(schema, count=5)

fg.generate_fixture_file("users", data, format="json")  # or "yaml" | "python"
```

Field types: `string` (with optional `options`), `int`, `float`, `bool`, `email`, `date`, `array`
(with `items: {type: ...}`).

### framework_adapter.py — `FrameworkAdapter`

```python
from framework_adapter import FrameworkAdapter, Framework, Language

fa = FrameworkAdapter(Framework.PYTEST, Language.PYTHON)
fa.generate_imports()                        # framework-specific imports
fa.generate_test_suite_wrapper("Cart", body)
fa.generate_test_function("add_item", body, description="should add an item")
fa.generate_assertion("result", "5", "equals")   # -> assert result == 5
fa.generate_setup_teardown(setup_code, teardown_code)
fa.detect_framework(code)                    # needs import markers, e.g. '@jest/'
```

`Framework` members: jest, vitest, pytest, unittest, junit, testng, mocha, jasmine.
`Language` members: typescript, javascript, python, java.

### metrics_calculator.py — `MetricsCalculator`

```python
from metrics_calculator import MetricsCalculator

mc = MetricsCalculator()
mc.calculate_complexity(source_code)
# {'cyclomatic_complexity': 2, 'cognitive_complexity': 3,
#  'testability_score': 100.0, 'assessment': 'Low complexity - easy to test'}

mc.calculate_test_quality(test_code)
# {'total_tests': 2, 'total_assertions': 1, 'avg_assertions_per_test': 0.5,
#  'isolation_score': 100.0, 'naming_quality': 20.0}

mc.analyze_execution_metrics(execution_data)
mc.calculate_all_metrics(source_code, test_code, coverage_data, execution_data)
mc.generate_metrics_summary()
```

### format_detector.py — `FormatDetector`

```python
from format_detector import FormatDetector

fd = FormatDetector()
fd.detect_language(code)            # needs >=3 matching patterns, else "unknown"
fd.detect_test_framework(code)      # e.g. "import pytest" -> "pytest"
fd.detect_coverage_format(content)
fd.suggest_test_file_name("math_utils.py", "pytest")   # -> "test_math_utils.py"
fd.analyze_project_structure(file_paths)
fd.detect_environment()
```

**Gotcha:** `detect_language` requires at least three pattern matches (def/class/import/comment/
trailing-colon for Python). Short one-liners like `"def f(x): return x"` return `"unknown"` — pass
multi-line code with imports.

### output_formatter.py — `OutputFormatter`

```python
from output_formatter import OutputFormatter

of = OutputFormatter()
of.format_coverage_summary(summary, detailed=False)
of.format_recommendations(recommendations, max_items=5)
of.format_test_results(results, show_details=False)
of.create_summary_report(coverage, metrics, recommendations)
of.should_show_detailed(data_size)
of.truncate_output(text, max_lines)
```

### Bundled sample data

- `assets/sample_input_python.json`, `assets/sample_input_typescript.json` — sample generator inputs.
- `assets/sample_coverage_report.lcov` — sample LCOV for `CoverageAnalyzer`.
- `assets/expected_output.json` — illustrates the intended output structure.

---

## Output format

Match the channel:

- **Claude Desktop / rich UI** — markdown with headers, tables, code blocks, and status markers.
  Summary first, details on request (progressive disclosure).
- **Claude Code CLI** — concise text, clear separators, minimal formatting, scannable.
- **API / CI** — JSON with machine-readable metrics.

Coverage reports should always state: line/branch/function percentages, the threshold, gaps with
file:line references, and P0/P1/P2 prioritized recommendations. Example shape:

```
Coverage Report — Overall: 63% (threshold: 80%)

P0 — Critical gaps (uncovered error paths):
  auth/login.py:42-58        handle_expired_token()        0% covered
  payments/process.py:91-110 handle_payment_failure()     0% covered

P1 — High-value gaps (core logic branches):
  users/service.py:77        update_profile() — else branch  0% covered

P2 — Low-risk gaps (utility / helper functions):
  utils/formatting.py:12     format_currency()             0% covered

Recommended: Generate tests for P0 items first to reach the 80% threshold.
```

Quality reviews should always give a score, detected smells by severity with fixes, and the
refactored code.

---

## Bounded autonomy rules

When generating tests unaided, decide when to stop and ask.

**Stop and ask when:**
- **Ambiguous requirements** — conflicting or unclear acceptance criteria.
- **Missing edge cases** — boundary values need domain knowledge (e.g. max transaction amount).
- **Test count exceeds 50** — present a summary and ask which areas to prioritize.
- **External dependencies unclear** — third-party APIs with undocumented behavior.
- **Security-sensitive logic** — auth, authorization, encryption, or payment flows need human
  sign-off on scenarios.

**Continue autonomously when:**
- Clear spec with numbered acceptance criteria.
- Straightforward CRUD with well-defined models.
- Well-defined API contracts (OpenAPI spec or typed interfaces).
- Pure functions with deterministic I/O.
- Existing test patterns in the codebase to follow.

---

## Reference patterns per language

### TypeScript / Jest

```typescript
describe("Cart", () => {
  describe("addItem", () => {
    it("should add a new item to an empty cart", () => {
      const cart = new Cart();
      cart.addItem({ id: "sku-1", name: "Widget", price: 9.99, qty: 1 });

      expect(cart.items).toHaveLength(1);
      expect(cart.items[0].id).toBe("sku-1");
    });

    it("should throw when quantity is zero or negative", () => {
      const cart = new Cart();
      expect(() =>
        cart.addItem({ id: "sku-1", name: "Widget", price: 9.99, qty: 0 })
      ).toThrow("Quantity must be positive");
    });
  });
});
```

### Python / Pytest (advanced patterns)

```python
# tests/conftest.py — shared fixtures
import pytest
from app.db import create_engine, Session

@pytest.fixture(scope="session")
def db_engine():
    engine = create_engine("sqlite:///:memory:")
    yield engine
    engine.dispose()

@pytest.fixture
def db_session(db_engine):
    session = Session(bind=db_engine)
    yield session
    session.rollback()
    session.close()

# tests/test_pricing.py — parametrize for multiple cases
@pytest.mark.parametrize("subtotal, expected_discount", [
    (50.0, 0.0),    # Below threshold — no discount
    (100.0, 5.0),   # 5% tier
    (250.0, 25.0),  # 10% tier
    (500.0, 75.0),  # 15% tier
])
def test_calculate_discount(subtotal, expected_discount):
    assert calculate_discount(subtotal) == pytest.approx(expected_discount)
```

### Java / JUnit 5

```java
import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

class CalculatorTest {
    private Calculator calc;

    @BeforeEach
    void setUp() { calc = new Calculator(); }

    @Test
    @DisplayName("should add two positive numbers")
    void testAddPositive() { assertEquals(5, calc.add(2, 3)); }

    @ParameterizedTest
    @CsvSource({"1,2,3", "-1,1,0", "0,0,0"})
    void testAddVarious(int a, int b, int expected) {
        assertEquals(expected, calc.add(a, b));
    }
}
```

### Runner configuration

```ini
# pytest.ini
[pytest]
testpaths = tests
python_files = test_*.py
python_functions = test_*
addopts = --cov=src --cov-report=term-missing
```

```javascript
// jest.config.js
module.exports = {
  preset: 'ts-jest',
  testEnvironment: 'node',
  testMatch: ['**/*.test.ts'],
  collectCoverageFrom: ['src/**/*.ts'],
  coverageThreshold: { global: { branches: 80, lines: 80 } },
};
```

---

## CI/CD integration

Coverage flow: run tests with coverage -> emit LCOV/JSON/XML -> validate threshold -> upload to a
coverage service -> fail the build below threshold.

| Tool | Command | Output format |
|------|---------|---------------|
| Jest | `jest --coverage --coverageReporters=lcov` | LCOV |
| Pytest | `pytest --cov-report=xml` | Cobertura XML |
| JUnit/JaCoCo | `mvn jacoco:report` | JaCoCo XML |
| Vitest | `vitest --coverage` | LCOV/JSON |

Quality gates: `coverageThreshold` in `package.json` (Jest), `fail_under = 80` under
`[tool.coverage.report]` (Pytest), or a JaCoCo `COVEREDRATIO` rule of `0.80` (Maven).

Trend tracking alert thresholds: overall line coverage <80%, branch <70%, per-PR coverage delta
<-2%, suite runtime >5 min, flaky tests >0.

---

## Best practices (condensed)

- **Test behavior, not implementation** — tests should survive internal refactoring.
- **Arrange-Act-Assert** — keep setup minimal; extract shared setup to fixtures.
- **Isolate tests** — no shared mutable state; any order, parallel-safe.
- **Determinism** — no system time, no unseeded randomness, no flaky tests.
- **Fast** — unit tests <100ms; mock I/O; in-memory databases for integration.
- **Commit after every GREEN** — each green phase is a safe checkpoint.
- **Avoid coverage theater** — review assertion quality, not just the metric.
- **Version baselines:** Node 16+, Jest 29+, Vitest 0.34+, Python 3.8+, Pytest 7+, Java 11+,
  JUnit 5.9+, TypeScript 4.5+.

---

## Limitations

| Scope | Details |
|-------|---------|
| Unit-test focus | Integration and E2E tests need different patterns |
| Static analysis | The modules do not execute tests or measure runtime behavior — feed real runner output |
| Language support | TypeScript, JavaScript, Python, Java (Go is manual guidance only, see R6) |
| Report formats | LCOV, JSON, XML, Cobertura; other formats need conversion |
| Generated tests | Scaffolding with TODO markers — human review required for complex logic |
| Library, not CLI | The modules expose Python classes only; there is no command-line entry point |

---

## Corrections made (vs. the source member)

These were verified against the bundled code before writing, and are **high** confidence unless noted.

1. **CLI commands never existed.** Every `python scripts/<name>.py --flag ...` command in the
   original SKILL.md/README/HOW_TO_USE is non-functional: the modules have no `argparse` and no
   `__main__` block, so those commands exit 0 and do nothing. Replaced with the verified library
   API above. *(high)*
2. **Environment variables were never implemented.** `TDD_DEFAULT_FRAMEWORK`, `TDD_COVERAGE_THRESHOLD`,
   `TDD_VERBOSE`, and `TDD_OUTPUT_FORMAT` are read nowhere in the code. Dropped rather than
   restated. *(high)*
3. **`.tdd-guide.json` config file was never implemented.** No module loads it; the only
   `json.loads` calls parse coverage-report content. Dropped. *(high)*
4. **Fixture schema corrected.** `generate_mock_data` takes a flat `{field: {type, ...}}` dict, not
   `{"fields": [...]}` as the original examples imply; the wrong shape raises `AttributeError`.
   *(high)*
5. **Boundary `data_type` vocabulary corrected.** It is `int` (not `integer`) plus `string`, `array`,
   `date`, `email`, `url`; unknown values silently return `[]`. *(high)*
6. **Framework support disambiguated.** Generation supports 5 frameworks; adaptation/imports supports
   8. The Go example is retained as explicit manual-only guidance. *(high — verified against enums)*
7. **Naming-convention conflict resolved** as a framework constraint (R3). *(high)*
8. **Coverage-threshold conflict resolved** as a tiered table with a critical-path carve-out (R1).
   *(high)*
9. **Assertion-count conflict resolved** as "one logical assertion, <=3 raw" (R4). *(medium)*

---

## Confidence & unverified claims

- **High** — all API signatures, enum values, module behaviors, input shapes, and the corrections
  above: verified by executing each module in this session, not read from docstrings alone.
- **High** — the guidance content (red-green-refactor discipline, AAA, isolation/determinism/speed
  rules, tiered coverage targets, property-based and mutation testing rationale): internally
  coherent, operationally executable, and consistent with standard TDD practice.
- **Medium** — R4 (assertion-count reconciliation): the "<=3 raw assertions" gate is a reasonable
  reading of the source's own config default, but the source never explicitly reconciles the two
  statements; the rule is inferred, not quoted.
- **Medium** — the specific tiered numbers (80/70/90 line/branch/function, 85% mutation, 100%
  critical-path, <100ms, >5min): they are internally consistent and traceable to the source files,
  but they are heuristics, not empirically validated thresholds for any particular project. Treat
  them as defaults to calibrate per codebase.
- **Low/unverified** — the CI snippets (GitHub Actions, Codecov action versions, JaCoCo plugin
  versions) and tool version baselines were not executed or checked against current upstream
  releases in this session; verify against your toolchain before adopting verbatim. Cross-references
  to sibling skills (`spec-driven-workflow`, `focused-fix`, `senior-qa`, `code-reviewer`,
  `senior-fullstack`) are advisory and were not resolved against installed skills.
