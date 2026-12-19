# taskflow — Product Requirements Document

> Generated: 2026-09-19

## System Overview

<!-- TODO: Describe what taskflow does, its business context, and its primary users. Avoid implementation details. -->

## Summary

| Metric | Count |
|--------|-------|
| Pages | 4 |
| Backend endpoints | 4 |
| Client API calls | 3 |
| Integrated APIs | 3 |
| Mock APIs | 0 |
| Enums/Constants | 2 |
| Models/Entities | 0 |
| i18n | No |
| State Management | No |

## Module Overview

| Module | Pages | Core Functionality |
|--------|-------|--------------------|
| <!-- TODO: Group pages into modules by business domain --> | | |

## Page Inventory

| # | Page Name | Route | Module | Doc Link |
|---|-----------|-------|--------|----------|
| 1 | Home | `/` | <!-- TODO --> | [→](./pages/01-home.md) |
| 2 | Settings | `/settings` | <!-- TODO --> | [→](./pages/02-settings.md) |
| 3 | Users | `/users` | <!-- TODO --> | [→](./pages/03-users.md) |
| 4 | Users Detail | `/users/:id` | <!-- TODO --> | [→](./pages/04-users-detail.md) |

## Endpoint Inventory

| # | Resource | Method | Path | Doc Link |
|---|----------|--------|------|----------|
| 5 | Users | GET | `/api/users` | [→](./endpoints/05-users-get.md) |
| 6 | Users | POST | `/api/users` | [→](./endpoints/06-users-post.md) |
| 7 | Users | DELETE | `/api/users/:id` | [→](./endpoints/07-users-by-id-delete.md) |
| 8 | Users | GET | `/api/users/:id` | [→](./endpoints/08-users-by-id-get.md) |

## API Inventory (Client Calls)

See [appendix/api-inventory.md](./appendix/api-inventory.md) for the full list of API calls detected in client code, split into integrated, mock, and unknown.

## Global Notes

### Permission Model
<!-- TODO: Summarize the auth/role system if present in the code -->

### Common Interaction Patterns
<!-- TODO: Global rules — delete confirmations, default sort order, page size, error display, etc. -->
