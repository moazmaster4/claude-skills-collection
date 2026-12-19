# Input/Output Examples (verified against the shipped scripts)

Every output below was produced by actually running the scripts in
`scripts/` against the input shown. Reproduce with the same commands.

---

## RICE Prioritizer

**Input (`features.csv`):**
```csv
name,reach,impact,confidence,effort
Onboarding Flow,20000,massive,high,s
Search Improvements,15000,high,high,m
Social Login,12000,high,medium,m
Push Notifications,10000,massive,medium,m
Dark Mode,8000,medium,high,s
```

**Command:**
```bash
python scripts/rice_prioritizer.py features.csv --capacity 15
```

**Output:**
```
============================================================
RICE PRIORITIZATION RESULTS
============================================================

📊 TOP PRIORITIZED FEATURES

1. Onboarding Flow
   RICE Score: 20000.0
   Reach: 20000 | Impact: massive | Confidence: high | Effort: s

2. Search Improvements
   RICE Score: 6000.0
   Reach: 15000 | Impact: high | Confidence: high | Effort: m

3. Push Notifications
   RICE Score: 4800.0
   Reach: 10000 | Impact: massive | Confidence: medium | Effort: m

4. Social Login
   RICE Score: 3840.0
   Reach: 12000 | Impact: high | Confidence: medium | Effort: m

5. Dark Mode
   RICE Score: 2666.67
   Reach: 8000 | Impact: medium | Confidence: high | Effort: s


📈 PORTFOLIO ANALYSIS

Total Features: 5
Total Effort: 21 person-months
Total Reach: 65,000 users
Average RICE Score: 7461.33

🎯 Quick Wins: 1 features
   • Onboarding Flow (RICE: 20000.0)

🚀 Big Bets: 0 features


📅 SUGGESTED ROADMAP


Q1 - Capacity: 13/15 person-months
   • Onboarding Flow (RICE: 20000.0)
   • Search Improvements (RICE: 6000.0)
   • Push Notifications (RICE: 4800.0)

Q2 - Capacity: 8/15 person-months
   • Social Login (RICE: 3840.0)
   • Dark Mode (RICE: 2666.67)
```

---

## Customer Interview Analyzer

The analyzer splits text on sentence punctuation (`[.!?]+`) and its
JTBD patterns are **first-person only**. Feed it a cleaned transcript:
third-person narrative converted to the customer's own words, one
speaker's content, normal punctuation. Raw multi-speaker transcripts
with line-wrapped sentences produce poor sentence boundaries.

**Input (`interview.txt`):**
```
Jane is an enterprise PM at TechCorp. The biggest frustration in her
workflow is the lack of real-time collaboration. When she is working on
a PRD, she has to constantly ping her team on Slack to get updates. It
is really frustrating to wait for responses, especially on a tight
deadline. She has tried using Google Docs for collaboration, but it
does not integrate with her roadmap tools. She would pay extra for
something that just worked seamlessly. This happens literally every
day. She probably wastes 30 minutes a day on back-and-forth messages.
It is her biggest pain point right now. She wishes the tool could show
her team's updates in one place so that she could stop chasing people.
```

**Command:**
```bash
python scripts/customer_interview_analyzer.py interview.txt
```

**Output:**
```
============================================================
CUSTOMER INTERVIEW ANALYSIS
============================================================

📊 Overall Sentiment: NEGATIVE
   Score: -1.0
   Positive signals: 0
   Negative signals: 4

🔥 Pain Points Identified:

1. [MEDIUM] The biggest frustration in her
workflow is the lack of real-time collaboration...

2. [HIGH] It
is really frustrating to wait for responses, especially on a tight
deadline...

3. [MEDIUM] She probably wastes 30 minutes a day on back-and-forth messages...

4. [MEDIUM] It is her biggest pain point right now...

5. [MEDIUM] She wishes the tool could show
her team's updates in one place so that she could stop chasing people...

💡 Feature Requests:

1. [general] Priority: low
   "She wishes the tool could show
her team's updates in one place so that she could stop chasing people..."

💬 Key Quotes:
1. "She wishes the tool could show
her team's updates in one place so that she could stop chasing people"
2. "The biggest frustration in her
workflow is the lack of real-time collaboration"
3. "She probably wastes 30 minutes a day on back-and-forth messages"

📈 Metrics Mentioned:
30 minutes

🏢 Competitors Mentioned:
using
```

**JSON output (for aggregation across many interviews):**
```bash
python scripts/customer_interview_analyzer.py interview.txt --json
```

```json
{
  "pain_points": [
    {
      "quote": "The biggest frustration in her\nworkflow is the lack of real-time collaboration",
      "indicator": "frustrat",
      "severity": "medium"
    },
    {
      "quote": "It\nis really frustrating to wait for responses, especially on a tight\ndeadline",
      "indicator": "frustrat",
      "severity": "high"
    },
    {
      "quote": "She probably wastes 30 minutes a day on back-and-forth messages",
      "indicator": "waste",
      "severity": "medium"
    },
    {
      "quote": "It is her biggest pain point right now",
      "indicator": "pain",
      "severity": "medium"
    },
    {
      "quote": "She wishes the tool could show\nher team's updates in one place so that she could stop chasing people",
      "indicator": "wish",
      "severity": "medium"
    }
  ],
  "delights": [],
  "feature_requests": [
    {
      "quote": "She wishes the tool could show\nher team's updates in one place so that she could stop chasing people",
      "type": "general",
      "priority": "low"
    }
  ],
  "jobs_to_be_done": [],
  "sentiment_score": {
    "score": -1.0,
    "label": "negative",
    "positive_signals": 0,
    "negative_signals": 4
  },
  "key_themes": [],
  "quotes": [
    "She wishes the tool could show\nher team's updates in one place so that she could stop chasing people",
    "The biggest frustration in her\nworkflow is the lack of real-time collaboration",
    "She probably wastes 30 minutes a day on back-and-forth messages",
    "It is her biggest pain point right now",
    "It\nis really frustrating to wait for responses, especially on a tight\ndeadline"
  ],
  "metrics_mentioned": [
    "30 minutes"
  ],
  "competitors_mentioned": [
    "using"
  ]
}
```
