# Application startup and verification record

Run date: 2026-12-10 (Asia/Almaty). Environment: local Docker Compose development stack from this repository checkout.

- Built the API image and started PostgreSQL and Django API with `docker compose up --build -d --wait`. Host port `8000` was already occupied by a separate checkout, so this stack runs at `http://localhost:8002` via the ignored local `.env` setting `API_PORT=8002`.
- Demo seed completed: 120 synthetic loans. PostgreSQL counts: 22 users, 120 books, 120 loans, 90 renewal requests, 60 decision logs, 60 notifications.
- Django tests: 12 discovered, 12 passed, 0 failed.
- `python manage.py check`: no issues.
- `python manage.py spectacular --validate --fail-on-warn --file /tmp/openapi.yaml`: completed without diagnostics.
- Swagger UI and OpenAPI returned HTTP 200 at `http://localhost:8002/api/docs/` and `http://localhost:8002/api/schema/`.
- The static dashboard page returned HTTP 200 on `http://localhost:5173/dashboard/dashboard.html?api=http://localhost:8002`. The role-aware frontend is served at `http://localhost:5173/frontend/?api=http://localhost:8002`.
- Analyst JWT and summary returned HTTP 200. The API reported 90 requests (30 in each status), 10 overdue open loans, and 24 loans at risk within seven days.
- Reader JWT and GET routes for loans, renewal history, and notifications returned HTTP 200 (6, 5, and 3 rows respectively). Librarian JWT and prioritized queue returned HTTP 200 with 30 pending rows. These API checks did not change the seeded records. The new UI submits to these verified endpoints; browser interaction has not yet been performed.
- The six read-only SQL examples were executed against the seeded PostgreSQL database. See [`../sql/SQL_Queries_and_Results.md`](../sql/SQL_Queries_and_Results.md).

## Browser capture status

The API and static pages are running, but no genuine browser screenshots were saved in this environment. Use the manual capture procedure in [`../README.md`](../README.md) before the live presentation. No screenshot or browser interaction is claimed as verified here.

No passwords, signing keys, or tokens are included in this record. Local demo credentials are stored only in the ignored `.env` file.
