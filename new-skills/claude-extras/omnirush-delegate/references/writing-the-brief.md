# Writing the Brief for OmniRush & GPT-6 Astra

When delegating work to OmniRush in headless mode (`omnirush -p`), the model sees **only** what you put in the brief and the working tree files it reads. It does not share your ongoing context.

Follow this standard structure to ensure high precision:

```markdown
# TASK: [Clear 1-Line Objective]

## Context & Background
- Project Root: `/sdcard/NEXUS_LLM_WIKI` (or target repo)
- Active Domain: Sales / Marketing / Outbound
- Relevant Schema/Contract: `SCHEMA.md` and `systems/21_...`

## Files to Read First
- `path/to/source.json`
- `path/to/existing_terms.json`

## Files to Edit or Create
- Edit: `collections/sales/terms.json` (Append new canonical terms)
- Create: `reports/EXTRACTION_BATCH_001.md`

## Detailed Instructions & Step-by-Step Logic
1. Step 1...
2. Step 2...
3. Step 3...

## Critical Constraints
- DO NOT delete any existing files or fields.
- DO NOT hallucinate terms; extract only what is directly supported by verbatim quotes.
- Keep JSON formatting strictly valid.

## Report Contract
At the end of your run, output a summary table:
- Total items processed
- Touched file paths
- Any unhandled exceptions or ambiguities
```
