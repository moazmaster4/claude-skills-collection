# Users

> **Route:** `/users`
> **Module:** User Management
> **Source:** `/root/skills_merged/code-to-prd/examples/taskflow/app/users/page.tsx`
> **Generated:** 2026-09-19

## Overview

The Users page is the administrative directory of every account in TaskFlow. An
admin lands here to find a specific person, check their role or status, add a new
account, or remove one. It is the only place in the product where user records
can be created or deleted.

## Layout

- **Filter bar (top):** free-text search input on the left, a status dropdown in
  the middle, and a primary "New User" button on the right.
- **Data table (center):** five columns — Name, Email, Role, Status, Actions.
  Occupies the full width below the filter bar.
- **Pager (bottom):** "Previous" button, current page number, "Next" button.
- **Create modal (overlay):** a form with Name, Email, and Role fields, plus
  Save / Cancel buttons.
- **Delete modal (overlay):** a confirmation prompt with Delete / Cancel buttons.

## Fields

### Search / Filters

| Field | Type | Required | Options / Enum | Default | Notes |
|-------|------|----------|---------------|---------|-------|
| Search keyword | text (`type="search"`) | no | — | `""` | Matches name or email. Server-side filtering `[TBC]` — the request sends `keyword` but the backend handler does not yet apply it. |
| Status | select | no | `STATUS_MAP`: active → "Active", inactive → "Inactive", suspended → "Suspended" | `""` ("All statuses") | Relabels rows via `STATUS_MAP`; the value sent is the raw key, not the label. |
| Page | hidden / pager | no | — | `1` | Advances in steps of 1. |

### Data Table

| Column | Format | Sortable | Filterable | Notes |
|--------|--------|----------|-----------|-------|
| Name | Link (`<a>`) | no | via keyword | Click navigates to `/users/:id`. |
| Email | Plain text | no | via keyword | — |
| Role | Plain text | no | no | Renders the raw `UserRole` enum value (`admin` / `manager` / `user`), lowercase — no label map exists for roles. |
| Status | Plain text | no | via Status dropdown | Renders the `STATUS_MAP` label, e.g. "Active". |
| Actions | Button | — | — | "Delete" only. |

### Actions

| Button | Visibility Condition | Behavior |
|--------|---------------------|----------|
| New User | Always visible | Opens the Create modal. |
| Delete | `user.role === 'ADMIN'` — the row's own role, **not** the signed-in user's role | Opens the Delete confirmation modal for that row. |
| Previous | `page > 1` | Decrements the page number. |
| Next | `users.length >= 20` | Increments the page number. |

## Interactions

### Page Load

On mount, `useQuery` fires `listUsers({ page: 1 })` with empty keyword and status.
The table renders `data.data.items`; while the request is in flight a "Loading…"
placeholder is shown. There is no default sort order requested and no persisted
filter state — every visit starts from page 1 with empty filters.

### Search

- **Trigger:** every keystroke in the search input (`onChange`).
- **Behavior:** updates `keyword` and resets `page` to 1. The query key
  `['users', { keyword, status, page }]` changes, so TanStack Query refetches.
  There is **no debounce** — one request per keystroke.
- **Special rules:** clearing the field sends `keyword: undefined` (not an empty
  string), so an empty search is indistinguishable from "no search applied".

### Filtering by status

- **Trigger:** change of the dropdown (`onChange`).
- **Behavior:** updates `status` and resets `page` to 1.
- **Special rules:** "All statuses" is the empty string and is sent as
  `undefined`, matching the keyword convention.

### Create / Edit

- **Trigger:** the "New User" button. **There is no edit capability on this page.**
- **Modal/drawer content:** a form with Name (text, `required`, `maxLength=50`),
  Email (`type="email"`, `required`, `maxLength=120`), and Role (select,
  `defaultValue="USER"`).
- **Validation:** browser-native only — required, email format, and the two length
  caps. No client-side duplicate-email check.
- **On submit:** calls `createUser({ name, email, role })`. While pending, the
  Save button is disabled. On success, the `users` queries are invalidated (the
  list refetches) and the modal closes.
- **On failure:** the modal stays open and a static error message is shown:
  "Could not create user. Check the email is unique." The text is hardcoded, not
  derived from the server response.

### Delete

- **Trigger:** the row-level "Delete" button (visible only when that row's
  `role === 'ADMIN'`).
- **Confirmation:** a modal: "Permanently delete **{name}** ({email})? This cannot
  be undone." with Delete and Cancel buttons.
- **On confirm:** calls `deleteUser(id)`. While pending the Delete button is
  disabled. On success the `users` queries are invalidated and the modal closes.
- **On failure:** no error UI is rendered for a failed delete — the modal stays
  open with no feedback. `[TBC]`
- **Special rules:** deleting an ADMIN row is permitted; deleting a MANAGER or
  USER row has no affordance at all, since the button never appears.

## API Dependencies

| API | Method | Path | Trigger | Integrated | Notes |
|-----|--------|------|---------|-----------|-------|
| `listUsers` | GET | `/api/users` | Mount; any change to keyword / status / page | yes | Sends `page`, `keyword`, `status` as query params. Expects `{ items, total, page }`; `total` is returned but never rendered. |
| `createUser` | POST | `/api/users` | Create modal submit | yes | Sends `{ name, email, role }`. Expects the created user. |
| `deleteUser` | DELETE | `/api/users/:id` | Delete modal confirm | yes | Expects 204 No Content. |

The Status filter uses the `STATUS_MAP` constant (`active` / `inactive` /
`suspended`) and the Role select uses the `UserRole` enum (`admin` / `manager` /
`user`) — see `appendix/enum-dictionary.md`.

## Page Relationships

- **From:** Home (`/`) — the "Manage users" link navigates here with no params.
- **To:** Users Detail (`/users/:id`) — clicking a row's Name navigates to
  `/users/{user.id}`. The id is the record's server id; no other context is passed.
- **Data coupling:** after a successful create or delete, the `users` query cache
  is invalidated, so this list refetches. The detail page's `['user', id]` cache
  is **not** invalidated, so a just-deleted user may still render on the detail
  page until that query is re-fetched. `[TBC]`

## Business Rules

- **Deletion is gated on the row's own role, not the viewer's role.** Any
  signed-in user who can reach `/users` can delete an admin account. There is no
  client-side guard on the viewer's permissions, and the backend handler does not
  check one either. Treat this as a security finding to confirm with the team, not
  as intended behavior. `[TBC]`
- **Pagination boundary:** the Next button is disabled when fewer than 20 rows
  return, using `PAGE_SIZE = 20` as an implicit page-size contract with the API.
  The API does not advertise its page size, so the two must be kept in sync
  manually. `[TBC]`
- **Soft vs hard delete is unspecified.** The backend returns 204 with no body;
  nothing in the codebase indicates whether the row is removed or archived, and
  the confirmation copy claims the action "cannot be undone". `[TBC]`
