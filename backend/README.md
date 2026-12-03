# KBTU Library Loan Renewal Backend

## Run with Docker Compose

From the repository root, run:

```sh
# Create local credentials once and keep them for the lifetime of the database volume.
if [ ! -e .env ]; then
  (umask 077; printf 'POSTGRES_PASSWORD=%s\nDJANGO_SECRET_KEY=%s\n' \
    "$(openssl rand -hex 24)" "$(openssl rand -hex 32)" > .env)
fi
docker compose up --build -d --wait

# Choose a demo-only password when a fresh database is seeded.
printf 'Demo account password: '
stty -echo
IFS= read -r DEMO_PASSWORD
stty echo
printf '\n'
docker compose exec api python manage.py seed_demo --password "$DEMO_PASSWORD"
unset DEMO_PASSWORD
docker compose exec api python manage.py test --noinput
```

Compose waits for PostgreSQL and applies migrations before exposing the development API at `http://localhost:8000`. Swagger UI is available at `/api/docs/`. Use the [API reference](../docs/Backend_API.md) for endpoint contracts and examples.

The optional demo command creates 20 readers (`demo.reader01` through `demo.reader20`), `demo.librarian`, and `demo.analyst`, plus 120 books, 120 loans, 90 renewal requests, 60 decision logs and 60 notifications on an empty database. Re-running it preserves existing demo rows and credentials. Use a disposable development database for this dataset.

## Run against local PostgreSQL

Use Python 3.14 or an existing compatible virtual environment and an empty PostgreSQL database. The database role needs permission to create a separate test database for Django's test runner.

```sh
cd backend
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt

export POSTGRES_DB=kbtu POSTGRES_USER=kbtu
printf 'PostgreSQL password: '
stty -echo
IFS= read -r POSTGRES_PASSWORD
stty echo
printf '\n'
export POSTGRES_PASSWORD
export POSTGRES_HOST=127.0.0.1 POSTGRES_PORT=5432
export DJANGO_SECRET_KEY="$(openssl rand -hex 32)" DJANGO_DEBUG=1
python manage.py migrate
printf 'Demo account password: '
stty -echo
IFS= read -r DEMO_PASSWORD
stty echo
printf '\n'
python manage.py seed_demo --password "$DEMO_PASSWORD"
unset DEMO_PASSWORD
python manage.py test --noinput
python manage.py spectacular --validate --fail-on-warn --file /tmp/kbtu-openapi.yaml
python manage.py runserver
```

Set `CORS_ALLOWED_ORIGINS` to a comma-separated list of frontend origins. Compose defaults to `http://localhost:5173`. Keep database credentials and the signing key in local configuration. For a deployed environment, configure `DJANGO_ALLOWED_HOSTS` and HTTPS with debug disabled.

Use `python manage.py createsuperuser` to provision a Django admin account. Admin access is controlled by Django staff permissions. API permissions use the account's current library role. An administrator can provision users, books and loans in Django admin.

## Data model and business rules

| PostgreSQL table | Part 2 columns |
| --- | --- |
| `users` | `id`, `full_name`, `email`, `role`, `is_active`, `created_at` |
| `books` | `id`, `isbn`, `title`, `author`, `category`, `call_number` |
| `loans` | `id`, `reader_id`, `book_id`, `borrowed_at`, `current_due_date`, `returned_at`, `status`, `renewal_count` |
| `renewal_requests` | `id`, `loan_id`, `requested_due_date`, `status`, `decline_reason`, `created_at`, `decided_at` |
| `decision_logs` | `id`, `request_id`, `reviewer_id`, `decision`, `previous_due_date`, `new_due_date`, `reason`, `created_at` |
| `notifications` | `id`, `user_id`, `request_id`, `message`, `is_read`, `created_at` |

Django retains its account authentication fields, and notifications retain `read_at` to support idempotent marking. Loan status, audit decision, and notification read flags are generated from their underlying fields by PostgreSQL. Accounts with email addresses have a unique email. Reader, librarian and admin roles match the ERD, and the read-only analyst role supports integrations. The admin role can access analytics. Django admin site access still requires Django staff permissions.

- **R1 and R7** The reader's open-loan list includes titles and current due dates. Readers can access only their own loans, requests and notifications. Only librarians can review the staff queue or make decisions.
- **R2 and R3** A loan is open while its return date is empty. New requests must arrive before the calendar due date in Asia/Almaty. Submission takes a loan row lock, and a PostgreSQL partial unique index enforces one `PENDING` request per loan.
- **R4** The queue sorts by the loan’s live `current_due_date`, then submission time and request ID. `requested_due_date` preserves the submission snapshot. The Part 2 partial snapshot index remains available on the renewal table.
- **R5 and R6** The librarian supplies a later date on approval or a reason on decline. Approval updates the loan and increments its renewal count. Decline keeps both values. Reader history shows the request status and the due date recorded at approval.
- **R8** Submission and review use the same loan row lock. A decision, audit record, notification and any due-date and renewal-count update commit together. A competing decision receives a conflict after the first decision commits.

Set `LIBRARY_MAX_RENEWALS` and `LIBRARY_MAX_EXTENSION_DAYS` as optional numeric environment settings once library policy is confirmed. The development defaults permit any number of renewals and any later due date. Use default settings to generate the demo dataset. Notifications are in-app.

The incremental migrations retain existing IDs and backfill request due dates from the audit record or the current loan due date when historical data is unavailable. They backfill decision details and approved-renewal counts from existing records. Resolve duplicate nonblank email addresses before applying the unique email migration.

The Docker Compose setup runs the API and database on a local development host. For cloud or campus deployment, put the service behind an HTTPS reverse proxy, supply certificates and secrets, and configure the Django hosts for the deployment. The reader/staff UI, BI dashboard, and AI proof of concept are separate team deliverables.
