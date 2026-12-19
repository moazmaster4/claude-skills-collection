---
name: ProductHunt Monitoring Workflow
filename: producthunt-monitoring-workflow.md
---

# ProductHunt Monitoring Workflow

**What it does:**
Automatically scrapes daily ProductHunt launches, enriches each company with LinkedIn data and headcount, finds the founders/co-founders, and then bulk-finds and verifies their email addresses — all written into a single Google Sheet.

---

## Module 1: Scraping ProductHunt (Scheduled)

- **Trigger:** Schedule Trigger — runs on a set interval (daily)
- **Steps:**
  1. Get today's date in YYYY-MM-DD format
  2. Call the Apify ProductHunt Scraper API with today's date — returns all products launched that day including name, description, website URL, and categories
  3. Extract key fields: Product Name, Description, Domain (website URL), Categories
  4. Append each product as a new row in Google Sheets ("Latest ProductHunt Launches" → Sheet1)
  5. Loop through each row in batches of 10
  6. For each product: fetch the website content as markdown using a self-hosted markdown converter service
  7. Send the markdown to OpenRouter (Grok model via API) with the prompt: "What is this software about? Explain in plain, non-technical words"
  8. Write the AI-generated plain-English description back to the "Detailed Description" column in Google Sheets, matched by Domain Name
- **Tools / APIs used:** Apify (ProductHunt Scraper actor), Google Sheets, OpenRouter API (Grok model), self-hosted markdown converter
- **Input:** Today's date
- **Output:** Google Sheet populated with: Date, Product Name, Domain Name, Description, Categories, Detailed Description
- **Notes:** Loops in batches of 10. The AI step runs per product inside the loop, so each product gets its own Detailed Description written back individually.

---

## Module 2: Company Enrichment (Webhook-triggered)

- **Trigger:** Webhook — called by Module 1 at the end of its loop via an internal HTTP request
- **Steps:**
  1. Read all rows from the Google Sheet
  2. Loop through rows in batches of 10
  3. For each row: call Prospeo's Company Enrichment API using the Domain Name
  4. Check if the response contains an error — if no error, proceed; if error, skip and continue loop
  5. Update the Google Sheet row (matched by Domain Name) with: Company LinkedIn URL, Headcount, Location (country), Domain (clean), Active Hiring (first open job title or "NO JOB")
- **Tools / APIs used:** Google Sheets, Prospeo API (company enrichment endpoint)
- **Input:** Domain Name from each sheet row
- **Output:** Google Sheet updated with LinkedIn URL, headcount, location, active hiring status per company
- **Notes:** Errors from Prospeo (e.g. company not found) are caught and skipped — the loop continues regardless.

---

## Module 3: Finding People in the Company (Webhook-triggered)

- **Trigger:** Webhook — called by Module 2 at the end of its loop via an internal HTTP request
- **Steps:**
  1. Read all rows from the Google Sheet
  2. Filter: only process rows that have both a Company LinkedIn URL AND a Domain — skip rows missing either
  3. Loop through filtered rows in batches of 10
  4. For each row: call Prospeo's Search Person API filtering by company domain and job titles "Founder" or "Co-Founder"
  5. Check if the response is an AxiosError (API failure) — if not an error, write results to sheet
  6. Update the Google Sheet row (matched by Domain Name) with: First Name, Last Name, LinkedIn Profile URL, Job Title — taken from the first result returned
- **Tools / APIs used:** Google Sheets, Prospeo API (search-person endpoint)
- **Input:** Domain (clean) and Company LinkedIn URL from each sheet row
- **Output:** Google Sheet updated with founder's First Name, Last Name, LinkedIn URL, Title per company
- **Notes:** Only takes the first person result (`results[0]`). Rows without both LinkedIn URL and Domain are skipped entirely.

---

## Module 4: Email Finding (Webhook-triggered)

- **Trigger:** Webhook — called by Module 3 at the end of its loop via an internal HTTP request
- **Steps:**
  1. Read all rows from the Google Sheet
  2. Filter: only process rows that have both a First Name AND a Last Name
  3. For qualifying rows: extract First Name, Last Name, and Website (Domain) into a clean structure
  4. Aggregate all qualifying rows into a single list
  5. Format the data as an array of `[First Name, Last Name, Website]` arrays
  6. Submit the entire list as a bulk email search job to Icypeas API ("email-search" task)
  7. Poll Icypeas for the search file status — wait 30 seconds between checks until `in-progress = 0` and `found > 0`
  8. Once complete: read the bulk results from Icypeas
  9. Check if there are more results to paginate through — if yes, loop with pagination; if no, stop
  10. Split out individual results, extract: first name, last name, email, certainty score
  11. Filter: only process rows where an email was actually found (not empty)
  12. Process results in batches of 50 — for each: look up the matching row in Google Sheets by First Name + Last Name, then update the sheet with Email and Verification Status (Icypeas certainty score)
- **Tools / APIs used:** Google Sheets, Icypeas API (bulk-search and search-files endpoints)
- **Input:** First Name, Last Name, Domain from sheet rows
- **Output:** Google Sheet updated with Email and Verification Status per person
- **Notes:** Uses a polling loop (Wait 30s → check status → repeat) until Icypeas finishes processing. Results are paginated if the dataset is large. Batches of 50 rows are processed at a time for the Google Sheets update step.

---

## Full data flow (end to end)

Every day the schedule fires, scrapes all ProductHunt launches, drops them into Google Sheets, and uses an AI model to generate plain-English product descriptions. When Module 1 completes, it fires a webhook to kick off Module 2, which enriches each company with LinkedIn and headcount data from Prospeo. Module 2 fires a webhook to kick off Module 3, which searches for founders at each company via Prospeo and writes their names and LinkedIn profiles back to the sheet. Module 3 fires a webhook to kick off Module 4, which takes all the founders with names, submits them as a bulk email search to Icypeas, waits for results, and writes verified emails back to the sheet. The end result: one Google Sheet row per ProductHunt launch, fully enriched with company data, founder identity, and a verified email address.

## All integrations in this workflow

- **Apify** (ProductHunt Scraper actor) — scrapes daily ProductHunt launches by date
- **Google Sheets** — central data store; all modules read from and write to the same sheet
- **Self-hosted markdown converter** — converts product websites into markdown text for AI processing
- **OpenRouter API** (Grok model) — generates plain-English product descriptions from website content
- **Prospeo API** (company enrichment) — returns LinkedIn URL, headcount, location, hiring status from a domain
- **Prospeo API** (search-person) — finds founders/co-founders at a company by domain and job title filter
- **Icypeas API** (bulk email search) — takes a list of names + domains and returns verified email addresses with certainty scores
