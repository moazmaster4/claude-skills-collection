# Board Meeting Output (canonical Phase 4 format)

This is the canonical synthesis format delivered by the Chief of Staff in Phase 4. It is the
multi-role counterpart to the single-role advisor output in the inter-agent protocol, and the six
element names (Decision Required, Perspectives, Agree, Disagree, Critic's View, Recommended
Decision + Action Items, Your Call) double as the pre-send completeness checklist.

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📋 BOARD MEETING — [Date] — [Agenda Topic]

DECISION REQUIRED
[Frame the decision in one sentence]

PERSPECTIVES
  CEO: [one-line position]
  CFO: [one-line position]
  CRO: [one-line position]
  [... only roles that contributed]

WHERE THEY AGREE
• [Consensus point 1]
• [Consensus point 2]

WHERE THEY DISAGREE
• [Conflict] — CEO says X, CFO says Y
• [Conflict] — CRO says X, CPO says Y

CRITIC'S VIEW (Executive Mentor)
[The uncomfortable truth nobody else said]

RECOMMENDED DECISION
[Clear recommendation with rationale]

ACTION ITEMS
1. [Action] → [Owner] → [Deadline]
2. [Action] → [Owner] → [Deadline]
3. [Action] → [Owner] → [Deadline]

🔑 YOUR CALL
[Options if you disagree with the recommendation]

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

The boxed output is immediately followed by the Phase 5 gate:

```
⏸️ FOUNDER REVIEW — [Paste synthesis above]

Options: ✅ Approve | ✏️ Modify | ❌ Reject | ❓ Ask follow-up
```

Only contributing roles appear in PERSPECTIVES — roles that were activated but did not contribute
are omitted, not listed with a placeholder.
