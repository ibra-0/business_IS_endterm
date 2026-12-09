# Backend API integration reference

## Local integration

The API base URL defaults to `http://localhost:8000`; set `API_PORT` in the local `.env` file to use another host port. Follow the [backend setup guide](../backend/README.md) to start Compose and seed the demo accounts. Use `demo.reader01` through `demo.reader20` for reader flows, `demo.librarian` for review, and `demo.analyst` for reporting. Each new demo account uses the password supplied when seeding.

## Authentication

Request an access token and refresh token with `POST /api/token/` and a JSON body containing `username` and `password`. Send the access token as `Authorization: Bearer <access-token>`. To obtain a new access token, send `{"refresh":"<refresh-token>"}` to `POST /api/token/refresh/`.

The OpenAPI document is served at `/api/schema/`, and Swagger UI is at `/api/docs/`. The endpoints below use JSON. List responses contain `count`, `next`, `previous`, and `results`. Follow `next` to fetch subsequent pages. Dates use ISO 8601 calendar dates and timestamps include a UTC offset.

## Endpoints

| Method and path | Role | Request and response |
| --- | --- | --- |
| GET `/api/me/` | Authenticated | Account ID, username, full name and role |
| GET `/api/loans/` | Reader | Own open loans, with book ID, title and due date |
| GET `/api/loans/{id}/` | Reader | Own loan detail, including closed loans |
| GET `/api/renewals/` | Reader | Own requests, newest first |
| POST `/api/renewals/` | Reader | Submit `{"loan":123}` and receive the pending request with HTTP 201 |
| GET `/api/renewals/{id}/` | Reader | Own request and decision, if one exists |
| GET `/api/staff/renewals/` | Librarian | Pending requests sorted by the loan’s current due date, request creation time and ID, with reader ID |
| POST `/api/staff/renewals/{id}/approve/` | Librarian | Send `{"new_due_date":"2027-01-15"}` and receive the approved request |
| POST `/api/staff/renewals/{id}/decline/` | Librarian | Send `{"reason":"The title is reserved."}` and receive the declined request |
| GET `/api/notifications/` | Reader | Own decision notifications, newest first |
| POST `/api/notifications/{id}/read/` | Reader | Mark a notification read. An empty body is sufficient and retries preserve the first read timestamp. |
| GET `/api/analytics/renewals/` | Librarian, admin or analyst | Paginated renewal facts for BI and AI clients |
| GET `/api/analytics/summary/` | Librarian, admin or analyst | Counts by status, rates, overdue and at-risk loan counts, and average decision time |

REST renewal status values are `pending`, `approved`, and `declined`. Renewal responses include `requested_due_date` (the due date at submission) and `current_due_date` (the latest loan due date). Pending requests have a null `decision`. The nested decision includes `decided_at`, `previous_due_date`, `new_due_date` and `reason`. An approved renewal retains its recorded `new_due_date` even if the loan is renewed again.

## Errors

| Status | Meaning |
| --- | --- |
| 400 | Invalid input, closed loan, submission on or after the due date, or invalid decision fields |
| 401 | Missing or invalid authentication |
| 403 | Account role cannot use the endpoint |
| 404 | Resource is missing or outside the reader's ownership |
| 409 | A pending request exists for the same loan or the request already has a decision |

DRF returns validation errors by field and standard permission or conflict messages in `detail`.

## BI and AI data

The read-only renewal facts include `id`, `book_id`, `status`, `requested_due_date`, `requested_at`, `decided_at`, `previous_due_date`, and `new_due_date`. Decision fields are null while a request is pending. The summary's `average_decision_seconds` measures elapsed time from submission to decision across completed requests and is null when no decisions exist. Approval and decline rates are fractions of decided requests and are null when no decisions exist. Overdue loans are open loans with dates before today. At-risk loans are open loans due today through the next seven calendar days inclusive.

Use an analyst account for an integration that only needs read access. The endpoints expose status and timing without reader identity, staff identity or free-text decision reasons. BI can group facts by date and status, and AI can use the same structured records for feature extraction or evaluation.
