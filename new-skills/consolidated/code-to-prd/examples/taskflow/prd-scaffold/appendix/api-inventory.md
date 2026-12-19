# API Inventory

All API calls detected in client-side code, grouped by integration status.

## Integrated APIs

*Real HTTP calls found in the service layer.*

| Method | Path | Source | Notes |
|--------|------|--------|-------|
| GET | `/api/users` | user.ts | |
| POST | `/api/users` | user.ts | |
| DELETE | `/api/users` | user.ts | |

## Mock / Stub Services (no HTTP call found)

These modules return fixture data without making a real request, so they have no URL and never appear in the tables above. Reverse-engineer the missing backend spec from the data shape; do not document the mock as a real, integrated API.

- **dashboard.ts** — exports `getStats`
