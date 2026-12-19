# Stakeholder Communication Templates

Fill-in templates for reporting debt status to executives, product, engineering, and
customers. Audience-tailored, metric-driven, and free of jargon.

## Tailoring rules

- **Executives**: business impact, ROI, strategic implications.
- **Product**: feature impact, timeline risk, user experience.
- **Engineering**: technical detail, process, developer experience.
- **Customers**: reliability, performance, security benefits.

**Do**: quantify with specific metrics, give clear timelines, acknowledge trade-offs,
connect debt work to business outcomes, be proactive.
**Don't**: blame previous decisions or developers, lead with fear, bury people in
technical detail, promise without a plan, assume stakeholders understand the technical
implications.

**Cadence**: real-time for critical security issues and incidents; weekly team health
checks; monthly stakeholder updates; quarterly strategic reviews; as-needed for major
decisions.

## Monthly executive report

```
Subject: Technical Health Report - [Month] [Year]

EXECUTIVE SUMMARY
Overall Status: [EXCELLENT/GOOD/FAIR/POOR] - Health Score: [X]/100
Key Message: [One sentence on current state and trend]
Immediate Actions Required: [Yes/No] - [Brief explanation if yes]

BUSINESS IMPACT
- Development Velocity: [X]% impact on feature delivery speed
- Quality Risk: [LOW/MEDIUM/HIGH] - [Brief explanation]
- Security Posture: [X] critical issues, [X] high-priority issues
- Customer Impact: [Direct customer-facing implications]

FINANCIAL IMPLICATIONS
- Current Cost: $[X]K monthly in reduced velocity
- Investment Needed: $[X]K for critical issues (next quarter)
- ROI Projection: [X]% velocity improvement, $[X]K annual savings
- Risk Cost: Up to $[X]K if critical issues materialize

STRATEGIC RECOMMENDATIONS
1. [Priority 1]: [Action] - [Business justification] - [Timeline]
2. [Priority 2]: ...
3. [Priority 3]: ...

TREND ANALYSIS
- Health Score: [Previous] -> [Current] ([Improving/Declining/Stable])
- Debt Items: [Previous] -> [Current] ([Net change])
- High-Priority Issues: [Previous] -> [Current]

NEXT STEPS
- This Quarter: [Key initiatives and expected outcomes]
- Resource Request: [Additional resources needed, if any]
- Dependencies: [External dependencies or blockers]
```

The dashboard's `executive_summary` block supplies most of these fields directly:
`overall_status`, `health_score`, `total_debt_items`, `high_priority_items`,
`estimated_effort_hours`, `velocity_impact_percent`, and `key_insights`.

## Quarterly board-level report

```
Subject: Technical Debt & Engineering Health - Q[X] [Year]

| Metric          | Current | Target | Trend |
|-----------------|---------|--------|-------|
| Health Score    | [X]/100 | [X]/100| [^v->]|
| Velocity Impact | [X]%    | <[X]%  | [^v->]|
| Critical Issues | [X]     | 0      | [^v->]|
| Security Risk   | [LOW/MED/HIGH] | LOW | [^v->] |

STRATEGIC CONTEXT
Technical debt is deferred investment in the platform. The current portfolio has
[positive/negative/neutral] implications for growth capacity, competitive position,
risk profile, and team retention: [one line each].

INVESTMENT ANALYSIS
- Current Annual Cost: $[X]M in reduced productivity
- Proposed Investment: $[X]M over [timeframe]
- Expected ROI: [X]% productivity improvement, $[X]M NPV
- Risk Mitigation: $[X]M in avoided incident costs

RECOMMENDATIONS
1. [Immediate]: [Strategic action with business rationale]
2. [This Year]: [Medium-term initiative with expected outcomes]
3. [Ongoing]: [Process or cultural change needed]
```

## Sprint planning discussion (for product)

```
Subject: Tech Debt Impact on Sprint [X] Planning

SPRINT CAPACITY IMPACT
Affected user stories:
- [Story 1]: [X] point increase due to [debt issue]
- [Story 2]: [X]% risk of scope reduction due to [debt issue]
- [Story 3]: Blocked by [debt issue] - requires [X] points of debt work first

Recommended debt work this sprint:
- [Debt Item 1] ([X] points): Unblocks [Story Y]
- [Debt Item 2] ([X] points): Prevents [specific risk] in upcoming features

Trade-off analysis:
- If we fix debt: [X] points for features, [benefits for future sprints]
- If we don't:    [X] points for features, [accumulated costs and risks]

Recommendation: [Specific allocation suggestion with rationale]
```

The prioritizer's `sprint_allocation.sprint_plan` gives the packed per-sprint item lists;
its `recommendations` list gives the headline arguments.

## Feature impact assessment (for product)

```
Subject: Technical Debt Impact Assessment - [Feature Name]

| Debt Item | Impact | Effort to Fix | Recommendation |
|-----------|--------|---------------|----------------|
| [Item 1]  | [Description] | [X] points | Fix before / Work around / Accept |

DELIVERY IMPACT
- Timeline Risk: [LOW/MEDIUM/HIGH]
  Base estimate: [X] points
  Debt-adjusted estimate: [X] points ([X]% increase)
  Risk factors: [Specific risks and probabilities]
- Quality Risk: [LOW/MEDIUM/HIGH]
  [Specific quality concerns from debt]
  Mitigation: [Options for reducing risk]
- Future Feature Impact:
  This feature will [add to/reduce/not affect] the debt burden.
  Related future features will be [easier/harder/unaffected].

RECOMMENDATIONS
1. [Option 1]: [Approach with pros/cons]
2. [Option 2]: [Alternative approach with trade-offs]
3. Recommended: [Chosen approach with justification]
```

## Weekly team health check

```
Subject: Weekly Team Health Check - [Date]

DEBT BURDEN THIS WEEK
- New Debt Identified: [X] items ([categories])
- Debt Resolved: [X] items ([X] hours saved)
- Net Change: [Positive/Negative] [X] items
- Top Pain Points: [Developer-reported friction areas]

VELOCITY IMPACT
- Stories Affected by Debt: [X] of [Y] planned stories
- Estimated Overhead: [X] hours of extra work due to debt
- Blocked Work: [Any stories waiting on debt resolution]

TEAM SENTIMENT
- Frustration Level: [1-5] ([trend])
- Confidence in Codebase: [1-5] ([trend])
- Top Complaints: [Most common developer concerns]

ACTIONS THIS WEEK
- Debt Work Planned: [Specific items and assignees]
- Prevention Measures: [Process improvements or reviews]
- Escalations: [Issues needing management attention]
```

Sentiment scores are subjective — collect them the same way every week (same question,
same scale) or the trend means nothing.

## Architecture Decision Record (debt-aware)

```
Subject: ADR-[XXX]: [Decision Title] - Technical Debt Consideration

Status: [Proposed/Accepted/Deprecated]
Date: [YYYY-MM-DD]
Decision Makers: [Names]

CONTEXT
[Background and current situation]

TECHNICAL DEBT ANALYSIS
- Debt Created by This Decision:
  [Specific debt introduced]
  Estimated effort to resolve later: [X] points
  Interest rate: [impact over time]
- Debt Resolved by This Decision:
  [Existing debt addressed]
  Estimated effort saved: [X] points
  Risk reduction achieved
- Net Debt Impact: [Positive/Negative/Neutral]

DECISION
[What we decided]

RATIONALE
[Why, including debt trade-offs]

DEBT MANAGEMENT PLAN
- Monitoring: [How we'll track the debt introduced]
- Timeline: [When we plan to address it]
- Success Criteria: [How we'll know it's time to pay it down]

CONSEQUENCES
[Expected outcomes, including debt implications]
```

An ADR without a debt-management plan is how prudent-and-deliberate debt silently becomes
reckless-and-deliberate debt.

## Customer-facing: quality release notes

```
Subject: Platform Stability and Performance Improvements - Release [X.Y]

QUALITY IMPROVEMENTS
We've invested significant effort in improving reliability and performance. These
changes aren't feature additions, but they provide important benefits:

RELIABILITY ENHANCEMENTS
- Reduced Error Rates: [X]% fewer errors in [specific area]
- Improved Uptime: [X]% improvement in system availability
- Faster Recovery: [X]% faster recovery from service interruptions

PERFORMANCE IMPROVEMENTS
- Page Load Speed: [X]% faster loading for [specific features]
- API Response Time: [X]% improvement in response times
- Resource Usage: [X]% reduction in memory/CPU usage

SECURITY STRENGTHENING
- Vulnerability Resolution: Addressed [X] security findings
- Authentication Improvements: Enhanced login security and reliability
- Data Protection: Improved encryption and access controls

WHAT THIS MEANS FOR YOU
- Better User Experience: Fewer interruptions, faster responses
- Increased Reliability: Less downtime, more predictable performance
- Enhanced Security: Your data is better protected
```

## Customer-facing: incident communication

```
Subject: Service Update - [Brief Description] - [Status]

INCIDENT SUMMARY
- Impact: [Description of customer impact]
- Duration: [Start time] - [End time / Ongoing]
- Root Cause: [High-level, customer-appropriate explanation]
- Resolution: [What was done to fix it]

TECHNICAL DEBT CONNECTION
This incident was [directly caused by / contributed to by / unrelated to] technical debt.
- Contributing Factors: [How debt played a role, if any]
- Prevention Measures: [Debt work planned to prevent recurrence]
- Timeline: [When preventive measures will be completed]

IMMEDIATE ACTIONS
1. [Action 1 with timeline]
2. [Action 2 with timeline]
3. [Action 3 with timeline]

LONG-TERM IMPROVEMENTS
We're investing in [specific technical improvements] to prevent similar issues:
- Infrastructure: [Relevant infrastructure debt work]
- Monitoring: [Observability improvements planned]
- Process: [Development process improvements]
```

Only state a debt connection when the root-cause analysis actually supports it. Claiming
"technical debt" as a generic excuse erodes credibility faster than saying the cause is
still under investigation.

## Engineering all-hands: 5-slide deck

1. **Current state** — health score and trend, total debt items, high-priority count,
   velocity reduction.
2. **What we've accomplished** — items resolved, hours of future work saved, health-score
   delta, 2-3 concrete wins with business impact.
3. **Current focus areas** — top 2-3 categories with item counts and business impact.
4. **Success stories** — problem -> solution -> outcome, before/after metrics, developer
   feedback.
5. **Looking forward** — quarter goals, major initiatives, specific asks of the team.

## Sprint retrospective (debt focus)

**What went well**: debt work completed and its impact; process improvements; cross-team
collaboration wins.
**What didn't**: obstacles, scope creep beyond estimates, communication gaps.
**Action items**: process changes, estimation/prioritisation improvements, prevention
changes, tooling gaps.
