# KBTU Library Loan Renewal Service

An academic working prototype for reader loan-renewal requests and librarian decisions. The API is implemented with Django REST Framework and PostgreSQL, and runs locally through Docker Compose. The repository also includes a static HTML analytics dashboard and a standalone synthetic-data AI proof of concept. The demo records are synthetic; the project does not claim to represent live KBTU Library data or policy.

## Implemented scope

- JWT authentication with role and ownership checks for readers, librarians, and analysts.
- Reader-facing interface and API to list personal open loans, submit renewal requests, and view request history and notifications.
- Librarian-facing interface and API to inspect a due-date-prioritized queue and approve or decline requests with a reason.
- Atomic decision logging, due-date updates, request notifications, and a database constraint preventing duplicate pending requests for one loan.
- Analytics API and six-card dashboard: Total Renewal Requests, Pending Requests, Approval Rate, Average Decision Time, Overdue Loans, and At-Risk Loans.
- OpenAPI schema and Swagger UI; standalone logistic-regression notebook evaluated on synthetic data (not integrated into the live workflow).

## Run locally

See [`backend/README.md`](backend/README.md) for Docker Compose and direct PostgreSQL instructions. In brief, create local `.env` credentials, then run `docker compose up --build -d --wait`; seed with `docker compose exec api python manage.py seed_demo --password 'YOUR_LOCAL_DEMO_PASSWORD'`; run tests with `docker compose exec api python manage.py test --noinput`. The host port defaults to 8000 and can be set with `API_PORT` in `.env`. Swagger and OpenAPI are at `/api/docs/` and `/api/schema/` on that port.

With the API running, start one local static server at the repository root using `python3 -m http.server 5173 --bind 127.0.0.1`. Reader and librarian UI: `http://localhost:5173/frontend/?api=http://localhost:8002` when `API_PORT=8002` (omit the query parameter for port 8000). BI dashboard: `http://localhost:5173/dashboard/dashboard.html?api=http://localhost:8002`. Sign in as `demo.reader01`, `demo.librarian`, or `demo.analyst`; the local demo password is in the ignored `.env` file as `DEMO_PASSWORD`. Do not commit `.env` or share demo credentials.

## API guide

The full contracts and request examples are in [`docs/Backend_API.md`](docs/Backend_API.md). Main routes include `/api/token/`, reader loan and renewal routes under `/api/`, staff review and decision routes under `/api/`, `/api/notifications/`, and analyst-only `/api/analytics/summary/` and `/api/analytics/renewals/`. Swagger lists the exact route names and schemas.

## Project materials

- [Part 1 requirements and strategy (DOCX)](docs/Part1_Strategy_and_Requirements.docx) · [PDF](docs/Part1_Strategy_and_Requirements.pdf) · [Value Chain image](docs/Part1_Diagram.png)
- [Part 2 analysis and architecture](System%20Analyst%20%26%20Architect%20Part%202.docx)
- [Reader and librarian frontend](frontend/index.html) · [frontend run guide](frontend/README.md)
- [Diagram sources and schema notes](docs/diagrams/KBTU_Diagrams.md), with BPMN 2.0 models in [`docs/diagrams/`](docs/diagrams/) and a migration-aligned ERD.
- [Dashboard KPI definitions and API mapping](dashboard/KPI_documentation.md)
- [Final report source (LaTeX)](deliverables/Final_Project_Report.tex) · [PDF](deliverables/Final_Project_Report.pdf)
- [Final presentation (PPTX)](deliverables/Final_Project_Presentation.pptx) · [PDF](deliverables/Final_Project_Presentation.pdf)
- [Seven-minute defense script with four-minute live demo](deliverables/Defense_Script.md)
- [API reference](docs/Backend_API.md) · [SQL examples/results](evidence/sql/SQL_Queries_and_Results.md) · [test/startup record](evidence/testing/application_startup.md) · [AI experiment results](evidence/ai/AI_Experiment_Results.md)
- [Evidence index and genuine screenshot capture guide](evidence/README.md)

## Verification

Run `docker compose exec api python manage.py test --noinput` for the backend suite. The checked-in startup record documents the latest test and schema-check output. Reader and librarian screens and the BI dashboard are local static pages backed by the API. Capture genuine browser images during the live demo; no mock screenshots are included.

The demo seed creates 22 accounts, 120 books, 120 loans, 90 renewal requests, 60 decision logs, and 60 notifications. Date-dependent counts vary with the run date. AI metrics in the report are from the executed synthetic-data experiment and are not institutional performance measures.

## Team

| Name | Responsibility |
|---|---|
| Razyyev Ibrakhim | Project Manager & Business Analyst |
| Uralbayev Almat | System Analyst & Architect |
| Yeerhanati Bahetikailaide | Backend & Database Developer |
| Tilektes Ismail | Frontend & BI Developer |
| Tileuzhan Ayala | AI & Implementation Specialist |
