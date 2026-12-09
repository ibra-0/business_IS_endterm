# Frontend and BI dashboard

The repository currently includes a static HTML BI dashboard at `../dashboard/dashboard.html`. It connects to the Django API at `http://localhost:8000`, authenticates through `/api/token/`, reads summary metrics from `/api/analytics/summary/`, and loads renewal facts from `/api/analytics/renewals/`.

## Run

Start the backend and seed the demo account using `../backend/README.md`. Open `dashboard/dashboard.html` in a browser and sign in as `demo.analyst` using the password selected during seeding. The dashboard requires the API to be reachable from the browser and its configured CORS origin to permit the page origin.

## Displayed KPIs

The page displays six values: total renewal requests, pending requests, approval rate, average decision time, overdue open loans, and open loans due within seven days. The backend summary API supplies these measures. Definitions and additional context are in `../dashboard/KPI_documentation.md`.

This is a functional dashboard prototype, not a separate React/Vite application. No retail inventory or sales features are part of this project.
