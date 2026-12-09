# Application startup and verification record

Run date: 2026-12-10 (Asia/Almaty). Environment: local Docker Compose development stack.

- `docker compose up --build -d --wait`: completed successfully on 2026-12-09; subsequent `docker compose up -d --wait` reported both `db` and `api` healthy on 2026-12-10.
- Demo seed: 120 synthetic loans created. Observed database counts: 22 users, 120 books, 120 loans, 90 renewal requests, 60 decisions, 60 notifications.
- Django tests: 12 discovered, 12 passed, 0 failed. Django system check: no issues.
- OpenAPI: `python manage.py spectacular --validate --fail-on-warn --file /tmp/openapi.yaml` completed without diagnostics.
- Swagger UI: opened at `http://localhost:8000/api/docs/`; visible routes include analytics, loans, renewals, staff approvals/declines, notifications, and JWT tokens.

## Browser limitation

The browser security policy rejected navigation to the local dashboard using a `file://` URL. No workaround was attempted. Therefore dashboard visual rendering and authenticated Reader/Staff browser journeys are **not verified** in this record. The API schema and backend tests are not substitutes for those browser tests.

No passwords, signing keys, or tokens are stored in this evidence file.
