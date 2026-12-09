# Reader and librarian interface

`index.html` is a responsive, role-aware frontend for the Django REST API. It has no build step or third-party runtime dependency.

## Run locally

Start the Compose API and seed demo accounts as described in [`../backend/README.md`](../backend/README.md). Start a static server from the repository root so the frontend and BI dashboard share the CORS-approved origin:

```sh
python3 -m http.server 5173 --bind 127.0.0.1
```

Open `http://localhost:5173/frontend/?api=http://localhost:8002` when the API uses port 8002. With the default API port, use `http://localhost:5173/frontend/`. Sign in as `demo.reader01`, `demo.librarian`, or `demo.analyst` with the password used during `seed_demo`.

## Reader

- View personal open loans, current due dates, and renewal counts.
- Submit a renewal request and follow pending/approved/declined outcomes.
- View decision notifications and mark them read.

## Librarian

- Review pending requests in API priority order.
- Approve with a later due date or decline with a reason.
- See the queue refresh after a saved decision; the API creates the reader notification.

Analyst and admin roles receive a link to the six-KPI [BI dashboard](../dashboard/dashboard.html). The frontend keeps JWT access tokens in memory only and clears them on sign-out. Keyboard focus is visible on all controls. The UI calls only the existing permission-checked API; it does not add policy rules to the client.
