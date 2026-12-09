# Evidence index

- `testing/application_startup.md`: Compose health, Django test count, schema validation, Swagger route visibility, and browser limitation.
- `sql/SQL_Queries_and_Results.md`: actual PostgreSQL demo-seed counts and executed business-query results.
- `sql/project_queries.sql`: reproducible SQL queries using the current schema fields.
- `screenshots/`: create this directory and save genuine captures from the running app. No screenshots are included until they are captured from the real UI.
- `ai/AI_Experiment_Results.md`: executed logistic-regression experiment, holdout metrics and synthetic-data limitations.

## Live demonstration capture steps

1. Start the API and seed a local demo database using [`../backend/README.md`](../backend/README.md). Keep credentials out of screenshots.
2. Open `http://localhost:8002/api/docs/` and capture the rendered Swagger page as `screenshots/swagger.png`.
3. Open `http://localhost:5173/frontend/?api=http://localhost:8002`, sign in as `demo.reader01`, and capture the real loans/history view as `screenshots/reader.png`. Sign in as `demo.librarian` and capture the pending queue/actions as `screenshots/librarian.png`.
4. Open `http://localhost:5173/dashboard/dashboard.html?api=http://localhost:8002`, sign in as `demo.analyst`, and capture the live KPI cards as `screenshots/dashboard.png`.
5. Save images only after observing the actual local response. Crop out credentials. Add role, screen and synthetic-data context in adjacent captions. Never synthesize UI captures or alter displayed data.
