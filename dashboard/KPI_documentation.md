# KBTU Library dashboard KPI definitions

The HTML dashboard displays six KPI cards. It obtains one summary object from `GET /api/analytics/summary/` and renewal rows from `GET /api/analytics/renewals/`. The API requires analyst permission; log in with the seeded `demo.analyst` account and the password chosen at seed time.

| Exact dashboard label | Meaning and formula | API field / calculation | Unit | Use |
|---|---|---|---|---|
| Total Renewal Requests | All renewal requests recorded: `COUNT(renewal_requests.id)` | `total` | requests | Demand and workload volume |
| Pending Requests | Requests awaiting a staff decision: count where status is `PENDING` | `pending` | requests | Operational queue monitoring |
| Approval Rate | Approved divided by decided requests (`approved / (approved + declined)`) | `approval_rate` | percent | Review outcomes; excludes pending requests |
| Average Decision Time | Mean elapsed time from request to decision among decided requests | `average_decision_seconds`, formatted by the dashboard | elapsed time | Service turnaround monitoring |
| Overdue Loans | Open loans with due date earlier than the server's local date | `overdue_open_loans` | loans | Identify overdue exposure |
| At-Risk Loans | Open loans due from today through seven days from today, inclusive | `at_risk_open_loans` | loans | Plan reminders and staff attention |

The summary API also returns `approved`, `declined`, and `decline_rate`; these are used in the dashboard's status bars and management insights, but are not separate KPI cards. Approval and decline rates are `null` if there are no decided requests. `average_decision_seconds` is `null` if there are no decided requests. Dashboard formatting converts rates to percentages and time into a display duration. Date metrics use `timezone.localdate()` in Django settings, configured for Asia/Almaty.

## Data source and limitations

The page is a live API client, not a static sample-data dashboard. Its JavaScript calls `/api/token/`, `/api/analytics/summary/`, and `/api/analytics/renewals/` on `http://localhost:8000` by default. A different API origin can be supplied with the `api` query parameter, for example `?api=http://localhost:8002`. Compose's host port can be changed with `API_PORT` in the local `.env` file. Browser access can depend on the origin and configured CORS policy. Counts in the demo database are synthetic, and date-based values change with the date on which the seed and query are run.

## Decisions supported

- Operational, structured: staff monitor pending requests and due-date exposure when prioritizing service work.
- Managerial, semi-structured: a library manager can review workload and turnaround trends when considering staffing or process changes. A single demo snapshot is insufficient evidence for policy decisions.
