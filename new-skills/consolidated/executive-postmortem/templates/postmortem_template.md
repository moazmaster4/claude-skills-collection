# Executive Post-Mortem — Output Template

Fill in every bracketed field. Delete nothing — an empty field is a finding.

---

EVENT: [Name and date]
EXPECTED: [What was supposed to happen]
ACTUAL: [What happened]
IMPACT: [Quantified — money, time, customers, reputation. "Significant" is not quantified.]
MODE: [Full | Cluster | Light]

TIMELINE
[Date]: [What happened or was visible]
[Date]: ...

5 WHYS
1. [Why did X happen?] → Because [Y]
2. [Why did Y happen?] → Because [Z]
3. [Why did Z happen?] → Because [A]
4. [Why did A happen?] → Because [B]
5. [Why did B happen?] → Because [ROOT CAUSE]

(BRANCH 2 — only in Cluster mode)
1. [Why did X happen?] → Because [Y]
...

ROOT CAUSE: [One clear sentence. If you cannot write one sentence that would prevent
recurrence if acted on, you are in Cluster mode and have not found it yet.]

CONTRIBUTING FACTORS
• [Factor] — how it contributed
• [Factor] — how it contributed

WARNING SIGNS MISSED
• [Signal visible at what date] — why it wasn't acted on

WHAT WAS IN CONTROL: [List — process, criteria, capability, allocation, decisions]
WHAT WASN'T: [List — market, customer, competitor, macro]

CHANGE REGISTER
| Action | Owner | Due Date | Verification | Verify-by | If slipped |
|--------|-------|----------|--------------|-----------|------------|
| [Specific change] | [Name] | [Date] | [How to verify] | [Name] | [Escalation] |

VERIFICATION DATE: [Date of check-in]

CONDUCT REFERRALS (if any — detail stays in the HR/legal channel)
• [Referred on date] — [nature, one line]

---

## Quality Checks Before You Publish

- [ ] The event definition is specific enough that someone outside the company could tell what
      happened.
- [ ] The root cause passes the test: could a specific, concrete change prevent recurrence?
- [ ] No individual is named as a *cause* anywhere outside the change register and the conduct
      referral line.
- [ ] Every action has an owner, a date, a verification method, a verifier, and a slip escalation.
- [ ] At least one action addresses a *warning sign*, not just the outcome — otherwise the next
      failure arrives the same way.
- [ ] If the honest answer is "we would not change anything," the post-mortem says so out loud
      rather than inventing actions to look productive.
