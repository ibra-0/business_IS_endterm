# KBTU Library Loan Renewal Service — diagram sources

Editable diagram sources. The AS-IS and TO-BE models are BPMN 2.0 XML in this directory; open them in a BPMN modeler to inspect and lay out. The AS-IS model records the team's described current-state hypothesis and requires confirmation with library staff. TO-BE depicts API behavior. AI remains a separate proof of concept.

## 1. Value Chain

```mermaid
flowchart LR
  subgraph Support[Support activities]
    INFRA[Library infrastructure and service governance]
    HR[Staff skills and reader support]
    TECH[Library systems and catalogue technology]
    PROC[Collection acquisition and cataloguing]
  end
  subgraph Primary[Primary activities]
    IN[Collection intake and cataloguing]
    OPS[Circulation operations]
    LOAN[Reader searches and borrows a book]
    RENEW[Renewal request, review and due-date update]
    RETURN[Book return and availability]
    SERVICE[Reader status visibility and assistance]
  end
  INFRA --> OPS
  HR --> SERVICE
  TECH --> RENEW
  PROC --> IN --> OPS --> LOAN --> RENEW --> RETURN --> SERVICE
```

## 2. BPMN AS-IS (team-described current process)

The normative BPMN 2.0 source is [`KBTU_AS_IS.bpmn`](KBTU_AS_IS.bpmn). It has reader and staff pools, start/end events, user tasks, an eligibility gateway, sequence flows within each participant, and message flows between participants. The process narrative is a team hypothesis, not a confirmed observation of current library operations.

```mermaid
flowchart LR
  subgraph Reader[Reader]
    A((Need more time)) --> B[Check due date / contact library]
    H[Wait or follow up for status]
  end
  subgraph Staff[Library lending staff]
    C[Receive request through an informal channel] --> D[Find reader and loan manually]
    D --> E{Eligible under library policy?}
    E -->|Yes| F[Decide and record outcome]
    E -->|No| G[Explain decline]
    F --> I[Notify reader separately]
    G --> I
  end
  B --> C
  I --> H
```

## 3. BPMN TO-BE (implemented API workflow)

The normative BPMN 2.0 source is [`KBTU_TO_BE.bpmn`](KBTU_TO_BE.bpmn). It models reader, API and librarian participants; start/end events; validation and duplicate-request gateways; service tasks; staff decision; transaction outcome; and cross-participant message flows. AI is not in this implemented flow.

```mermaid
flowchart LR
  subgraph Reader[Reader client]
    A[Authenticate] --> B[View own open loans and due dates]
    B --> C[Submit renewal request]
    J[View request status and notifications]
  end
  subgraph API[Django REST API]
    D{Authenticated reader and eligible open loan?}
    E{Pending request already exists?}
    F[Create pending request]
    G[Return validation error]
    H{Librarian decision}
    I[Commit decision and audit record atomically]
    K[Create in-app notification]
  end
  subgraph Librarian[Library staff]
    L[Review prioritized pending queue] --> H
    M[Approve with later due date] --> H
    N[Decline with reason] --> H
  end
  C --> D
  D -->|No| G
  D -->|Yes| E
  E -->|Yes| G
  E -->|No| F --> L
  H --> I --> K --> J
  I -->|Approval updates due date| B
```

## 4. ERD (PostgreSQL tables and actual field names)

```mermaid
erDiagram
  users ||--o{ loans : reader
  books ||--o{ loans : item
  loans ||--o{ renewal_requests : has_attempts
  renewal_requests ||--o| decision_logs : decision
  users ||--o{ decision_logs : reviewer
  users ||--o{ notifications : recipient
  renewal_requests ||--o| notifications : outcome
  users {
    bigint id PK
    varchar username UK
    varchar full_name
    varchar email UK
    varchar role
    boolean is_active
    timestamptz created_at
  }
  books {
    bigint id PK
    varchar title
    varchar author
    varchar isbn
    varchar category
    varchar call_number
  }
  loans {
    bigint id PK
    bigint reader_id FK
    bigint book_id FK
    date borrowed_at
    date current_due_date
    date returned_at
    varchar status "generated OPEN/CLOSED"
    integer renewal_count
  }
  renewal_requests {
    bigint id PK
    bigint loan_id FK
    date requested_due_date
    varchar status
    text decline_reason
    timestamptz created_at
    timestamptz decided_at
  }
  decision_logs {
    bigint id PK
    bigint request_id FK_UK
    bigint reviewer_id FK
    varchar decision "generated"
    date previous_due_date
    date new_due_date
    text reason
    timestamptz created_at
  }
  notifications {
    bigint id PK
    bigint user_id FK
    bigint request_id FK_UK
    varchar message
    boolean is_read "generated from read_at"
    timestamptz read_at
    timestamptz created_at
  }
```

`loans.status`, `decision_logs.decision` and `notifications.is_read` are stored generated columns. The schema has one pending request per loan enforced by the partial unique constraint `one_pending_renewal_per_loan`; pending queue lookup uses the partial index `pending_renewal_queue_idx`. Renewal history can contain multiple decided requests per loan. Field names below reflect PostgreSQL column names after migration; `users` includes Django's inherited authentication fields.

### Migration-aligned PostgreSQL columns

| Table | Columns (type; PK/FK/unique/generated where applicable) |
|---|---|
| `users` | `id bigint PK`; `password varchar(128)`; `last_login timestamptz NULL`; `is_superuser bool`; `username varchar(150) UNIQUE`; `first_name varchar(150)`; `last_name varchar(150)`; `email varchar(254) NULL UNIQUE`; `is_staff bool`; `is_active bool`; `created_at timestamptz`; `role varchar(12)`; `full_name varchar(301)` |
| `books` | `id bigint PK`; `title varchar(255)`; `author varchar(255)`; `isbn varchar(13)`; `category varchar(10)`; `call_number varchar(80)` |
| `loans` | `id bigint PK`; `reader_id bigint FK → users.id`; `book_id bigint FK → books.id`; `borrowed_at date`; `current_due_date date`; `returned_at date NULL`; `status varchar(6) GENERATED STORED`; `renewal_count integer` |
| `renewal_requests` | `id bigint PK`; `loan_id bigint FK → loans.id`; `requested_due_date date`; `created_at timestamptz`; `status varchar(8)`; `decline_reason text`; `decided_at timestamptz NULL` |
| `decision_logs` | `id bigint PK`; `request_id bigint FK UNIQUE → renewal_requests.id`; `reviewer_id bigint FK → users.id`; `created_at timestamptz`; `previous_due_date date`; `new_due_date date NULL`; `reason text`; `decision varchar(8) GENERATED STORED` |
| `notifications` | `id bigint PK`; `user_id bigint FK → users.id`; `request_id bigint FK UNIQUE → renewal_requests.id`; `message varchar(600)`; `created_at timestamptz`; `read_at timestamptz NULL`; `is_read boolean GENERATED STORED` |

Foreign keys use `PROTECT`. Indexes: `loans_reader__913949_idx` on `(reader_id, returned_at, current_due_date)`; partial `pending_renewal_queue_idx` on `(status, requested_due_date, created_at, id)` where status is PENDING; and partial unique `one_pending_renewal_per_loan` on `loan_id` where status is PENDING. Django's standard auth tables also back the inherited `groups` and `user_permissions` many-to-many fields.

## 5. System Architecture

```mermaid
flowchart LR
  READER[Reader] --> UI[Reader API client]
  LIBRARIAN[Librarian] --> UI
  ANALYST[Analyst] --> DASH[Static HTML BI dashboard]
  UI -->|JSON over REST| API[Django REST Framework]
  DASH -->|JWT + analytics REST| API
  API --> AUTH[JWT authentication and role/ownership permissions]
  API --> DB[(PostgreSQL 18)]
  API --> SWAGGER[Swagger / OpenAPI]
  DB --> ENT[(users, books, loans, renewal_requests, decision_logs, notifications)]
  AI[Separate notebook AI PoC<br/>synthetic data; not integrated] -. research only .-> TEAM[Project evaluation]
  subgraph Compose[Local Docker Compose]
    API
    DB
  end
```

## Source mapping

- Value Chain: `docs/Part1_Diagram.png` and Part 1 strategy document; this source is a readable redraw of the stated lending value chain.
- AS-IS/TO-BE and architecture: `System Analyst & Architect Part 2.docx`, with BPMN 2.0 source checked against the backend workflow.
- ERD: `backend/accounts/models.py`, `backend/library/models.py`, `backend/renewals/models.py`, `backend/notifications/models.py` and migrations.
