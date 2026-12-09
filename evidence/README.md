# Evidence index

- `testing/application_startup.md`: Compose health, Django test count, schema validation, Swagger route visibility, and browser limitation.
- `sql/SQL_Queries_and_Results.md`: actual PostgreSQL demo-seed counts and executed business-query results.
- `sql/project_queries.sql`: reproducible SQL queries using the current schema fields.
- `screenshots/`: create this directory and save genuine captures from the running app. No screenshots are included until they are captured from the real UI.
- `ai/AI_Experiment_Results.md`: executed logistic-regression experiment, holdout metrics and synthetic-data limitations.

## Live demonstration capture steps

1. Start the API and seed a local demo database using [`../backend/README.md`](../backend/README.md). Keep credentials out of screenshots.
2. Open `http://localhost:8000/api/docs/`, expand the authentication and analytics routes, and capture the rendered Swagger page as `screenshots/swagger.png`.
3. Open `../dashboard/dashboard.html` in a browser, sign in with the seeded analyst account, wait for the API-backed KPI cards and request table, then capture `screenshots/dashboard.png`. Crop out any credentials.
4. Reader and librarian end-user pages are not implemented. To document those implemented service flows, use the Swagger UI with a seeded reader/librarian token: list the reader's loans, submit a valid renewal, inspect the staff queue, and record approve/decline. Capture Swagger requests and responses as `screenshots/reader-api-flow.png` and `screenshots/librarian-api-flow.png`; label them as API demonstrations, not dedicated user interfaces.
5. Save images only after observing the actual local response. Add date, role, endpoint, and demo-data context in adjacent captions. Never synthesize UI captures or alter displayed data.
