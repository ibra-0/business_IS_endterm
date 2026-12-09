# Application startup and verification record

Run date: 2026-12-10 (Asia/Almaty). Environment: local Docker Compose development stack from this repository checkout.

- Built the API image and started PostgreSQL and Django API with `docker compose up --build -d --wait`. Host port `8000` was already occupied by a separate checkout, so this stack runs at `http://localhost:8002` via the ignored local `.env` setting `API_PORT=8002`.
- Demo seed completed: 120 synthetic loans. PostgreSQL counts: 22 users, 120 books, 120 loans, 90 renewal requests, 60 decision logs, 60 notifications.
- Django tests: 12 discovered, 12 passed, 0 failed.
- `python manage.py check`: no issues.
- `python manage.py spectacular --validate --fail-on-warn --file /tmp/openapi.yaml`: completed without diagnostics.
- Swagger UI and OpenAPI returned HTTP 200 at `http://localhost:8002/api/docs/` and `http://localhost:8002/api/schema/`.
- The static dashboard page returned HTTP 200 on `http://localhost:5173/dashboard/dashboard.html?api=http://localhost:8002`. The role-aware frontend is served at `http://localhost:5173/frontend/?api=http://localhost:8002`.
- Analyst dashboard rendered live data in the browser after mapping its cards to the API's actual fields: 90 total, 30 pending, 50.0% approval, 24.6 hours average decision time, 10 overdue open loans, and 24 at-risk loans.
- Analyst JWT and summary returned HTTP 200. The same API values were observed: 90 requests (30 in each status), 10 overdue open loans, and 24 loans at risk within seven days.
- Reader JWT and GET routes for loans, renewal history, and notifications returned HTTP 200 (6, 5, and 3 rows respectively). Librarian JWT and prioritized queue returned HTTP 200 with 30 pending rows. These API checks did not change the seeded records. The new UI submits to these verified endpoints; browser interaction has not yet been performed.
- The six read-only SQL examples were executed against the seeded PostgreSQL database. See [`../sql/SQL_Queries_and_Results.md`](../sql/SQL_Queries_and_Results.md).

## Browser capture status

The librarian queue and analyst dashboard were visually inspected with live data; no screenshot files were saved. The reader UI's browser flow and keyboard traversal still need an acceptance check. Use the manual capture steps in [`../README.md`](../README.md) and save the required dashboard screenshot before submission.

No passwords, signing keys, or tokens are included in this record. Local demo credentials are stored only in the ignored `.env` file.
