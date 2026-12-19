---
name: AI ICP Qualifier & Segmentation
filename: ai-icp-qualifier-segmentation.md
---

# AI ICP Qualifier & Segmentation

**What it does:**
Takes a Google Sheet of leads with company domains, runs each through a 3-stage AI qualification pipeline — ICP scoring, backup scoring, and final segment assignment — then writes Segment, Company Type, ICP Tier, Reason, Final Segment, and Segment Reason back to the sheet.

---

## Module 1: ICP Qualifying & Scoring (Primary)

- **Trigger:** Manual — user clicks "Execute workflow"
- **Steps:**
  1. Set the target Google Sheet URL in a config node
  2. Extract the Spreadsheet ID and Sheet ID from the URL using regex
  3. Call the Google Sheets Batch Update API to insert 6 new columns at the start of the sheet: Segment, Company Type, ICP Tier, Reason, Final Segment, Segment Reason
  4. Read all rows from the sheet
  5. Filter: only process rows where "Company domain" is not empty
  6. Loop through qualifying rows in batches of 10
  7. For each row: send the Company Domain to an AI Agent (OpenRouter — Perplexity Sonar model) with a detailed ICP qualification prompt
  8. The prompt classifies companies as Tier 1 (perfect fit), Tier 2 (strong fit), or Disqualify, assigns 1–3 tags, and returns a company_type description and reason
  9. Parse the JSON output from the AI using a JavaScript code node
  10. Update the Google Sheet row (matched by Company domain) with: Segment (tags), Company domain, Company Type, ICP Tier, Reason
- **Tools / APIs used:** Google Sheets API (batchUpdate), Google Sheets (read/update), OpenRouter API (Perplexity Sonar model)
- **Input:** Company Domain from each sheet row
- **Output:** Google Sheet updated with Segment, Company Type, ICP Tier, Reason per company
- **Notes:** New columns are injected at the start of the sheet before any data is read. The AI prompt includes a detailed list of confirmed Tier 1 and Tier 2 examples and explicit disqualification rules.

---

## Module 2: ICP Qualifying & Scoring (Backup)

- **Trigger:** Runs sequentially after Module 1 — same execution, no separate trigger
- **Steps:**
  1. Read all rows from the same Google Sheet
  2. Filter: only process rows where Company domain is not empty AND Segment contains "Other" AND ICP Tier contains "Disqualify" — these are rows that may have been incorrectly classified
  3. Loop through filtered rows in batches of 10
  4. For each row: use Exa API to fetch the company's website content (with summary enabled)
  5. Send the scraped homepage content to an AI Agent (OpenRouter — GPT-5-nano model) with the same ICP qualification prompt, but now grounded in actual website text
  6. Parse the JSON output using a JavaScript code node
  7. Update the Google Sheet row (matched by Company domain) with: Segment, Company Type, ICP Tier, Reason
- **Tools / APIs used:** Google Sheets, Exa API (content fetch with summary), OpenRouter API (GPT-5-nano model)
- **Input:** Company domain from rows that were tagged "Other" / "Disqualify" in Module 1
- **Output:** Google Sheet updated with revised Segment, Company Type, ICP Tier, Reason for previously uncertain rows
- **Notes:** This module acts as a second-pass safety net. It scrapes the actual homepage and re-runs classification to catch companies that were wrongly disqualified by the domain-only analysis in Module 1.

---

## Module 3: Final Segment Assignment

- **Trigger:** Runs sequentially after Module 2 — same execution, no separate trigger
- **Steps:**
  1. Read all rows from the Google Sheet
  2. Filter: only process rows where ICP Tier does NOT contain "Disqualify" AND Final Segment is empty — i.e., qualified companies that haven't been segmented yet
  3. Loop through filtered rows in batches of 10
  4. For each row: check that Company domain is not empty
  5. Use Exa API to fetch full homepage content (no summary — full text)
  6. Send the scraped content to an AI Agent (OpenRouter — Grok model) with a detailed segmentation prompt
  7. The segmentation prompt assigns one of 5 segments based on primary use case:
     - Segment 1: Outreach Infrastructure (cold email, LinkedIn automation, inbox warming)
     - Segment 2: Data & Enrichment (contact finders, enrichment APIs, databases)
     - Segment 3: AI SDR & Sales Automation (AI SDRs, autonomous outreach agents)
     - Segment 4: GTM Intelligence & Signals (intent data, ABM, buyer triggers)
     - Segment 5: AI Content & Conversion (AI copywriting, SEO tools, landing pages)
  8. Parse the JSON output (domain, segment, reason) using a JavaScript code node
  9. Check that domain, Final Segment, and reason are all non-empty before writing
  10. Update the Google Sheet row (matched by Company domain) with: Final Segment, Segment Reason
  11. Check if the output object is empty — if not empty, loop continues; if empty, loop advances
- **Tools / APIs used:** Google Sheets, Exa API (full content fetch), OpenRouter API (Grok model)
- **Input:** Company domain from rows that are qualified (non-Disqualify) and missing a Final Segment
- **Output:** Google Sheet updated with Final Segment and Segment Reason per company
- **Notes:** Uses full homepage scrape (not summary) for richer context. Segment assignment is based on the company's PRIMARY use case. An unused HTTP Request node (Exa chat completions API) exists in the workflow but is not connected to the active flow — it appears to be a testing artefact.

---

## Full data flow (end to end)

The workflow starts manually. It first injects 6 new columns into the Google Sheet, then reads all rows and runs primary ICP qualification domain-by-domain using Perplexity Sonar, writing Tier, tags, and reason back to the sheet. A second pass immediately follows: rows that came back as "Other/Disqualify" are re-checked by scraping the actual website with Exa and re-scoring with GPT-5-nano. Finally, all qualified (non-Disqualify) rows without a Final Segment go through a third loop: Exa fetches the full homepage, Grok assigns one of 5 named segments, and the result is written back. The end result is a fully scored and segmented lead list with ICP tier, company type, tags, and segment assigned per row.

## All integrations in this workflow

- **Google Sheets** — central data store; columns are created, and rows are read and updated across all three stages
- **Google Sheets API (batchUpdate)** — used directly via HTTP Request to insert 6 new columns at the start of the sheet before processing
- **OpenRouter API (Perplexity Sonar)** — Module 1 AI model; classifies companies by ICP tier using domain name only
- **OpenRouter API (GPT-5-nano)** — Module 2 AI model; re-classifies uncertain companies using scraped homepage content
- **OpenRouter API (Grok)** — Module 3 AI model; assigns one of 5 named segments using full homepage content
- **Exa API (content with summary)** — Module 2; fetches summarized homepage content for uncertain companies
- **Exa API (full content)** — Module 3; fetches full homepage text for segment assignment
