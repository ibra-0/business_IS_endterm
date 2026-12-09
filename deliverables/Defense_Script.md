# Seven-minute defense script (verified scope)

## Team introduction

Razyyev Ibrakhim — Project Manager & Business Analyst; Uralbayev Almat — System Analyst & Architect; Yeerhanati Bahetikailaide — Backend & Database Developer; Tilektes Ismail — Frontend & BI Developer; Tileuzhan Ayala — AI & Implementation Specialist.

## 0:00–1:00 — Problem and goal

“Our project is the KBTU Library Loan Renewal Service, an academic prototype for making loan-renewal requests and decisions traceable. The project materials describe a manual, fragmented process, but we do not have measured KBTU service-time data. Our prototype therefore demonstrates a workflow and reporting concept, not a measured improvement at the library.”

## 1:00–2:00 — Design

“The backend uses Django REST Framework and PostgreSQL, with JWT authentication and role checks. The data model separates users, books, loans, requests, decision logs, and notifications. A request is processed transactionally, and a database constraint prevents multiple pending requests for the same loan. Swagger documents the API. The BI page is a static HTML client that reads the analytics API.”

## 2:00–6:00 — Live demo steps

1. Open `http://localhost:8000/api/docs/` and show the documented API groups.
2. Use the token endpoint with the seeded analyst account (use the password selected during seeding; do not put it in slides or evidence). Show the summary and renewal-facts endpoints. The six dashboard measures are request total, pending count, approval rate, mean decision time, overdue open loans, and loans due in seven days.
3. Open the dashboard HTML using the team's local browser method, authenticate as `demo.analyst`, and show live KPI values and the status filter. The page is a separate static client; it is not a reader portal.
4. Explain reader submission and staff approve/decline operations from the Swagger API contract. Demonstrate these only if the running seeded environment is ready and the outcome can be verified live. A successful API contract or unit test is not a substitute for a live completed transaction.
5. Show SQL evidence and actual seeded counts. State that the counts are synthetic.

Recovery: if authentication or the API fails, show the successful test summary and Swagger schemas, explain the issue, and do not assert the live action passed.

## 6:00–7:00 — AI, results, limitation

“The separate AI notebook proposes logistic regression on synthetic records. The Part 4 document reports its prior metrics, but we did not rerun the notebook in this environment, so we present those as author-reported, unverified results. It is not integrated with the backend. Before a pilot, the team would need approved real data, independent evaluation, privacy review, and a human-in-the-loop trial.”

## Likely questions

1. **What problem does it address?** Renewal tracking and decision visibility; operational impact at KBTU remains to be measured.
2. **Why Django and PostgreSQL?** They provide a structured API, relational integrity, transactions, and role-based endpoints for this prototype.
3. **How is access controlled?** JWT authentication plus role and ownership permissions on protected routes.
4. **How are duplicate pending renewals prevented?** Service-level locking and a PostgreSQL partial unique constraint.
5. **What is the database scale?** Seeded demo: 120 loans and books, 90 requests, 60 decisions and notifications, 22 users; all synthetic.
6. **What do the dashboard KPIs measure?** Six measures documented in `dashboard/KPI_documentation.md`, sourced from the analytics summary endpoint.
7. **Are the AI results real library performance?** No. We reran the notebook on a generated synthetic dataset; the holdout metrics characterize only that synthetic data.
8. **Can AI reject a renewal?** The proposed rule does not reject requests; higher-risk cases and holds remain with staff. It is not integrated into the API.
9. **What testing was completed?** Twelve Django tests, Django system check, OpenAPI validation, and SQL queries passed; browser workflows remain unverified.
10. **What is the next step?** Confirm policy with library staff, conduct browser acceptance testing, validate with approved real data, and run a limited human-supervised pilot.
