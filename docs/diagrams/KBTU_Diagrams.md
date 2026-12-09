# KBTU Library Loan Renewal Service — diagram sources

Editable Mermaid diagram source. Open this Markdown in a Mermaid-compatible viewer to render or export the diagrams. AS-IS steps are based on the team's Part 2 process narrative and remain a hypothesis pending confirmation with library staff. TO-BE depicts implemented API behavior; AI is explicitly shown as a separate PoC.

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

`loans.status`, `decision_logs.decision` and `notifications.is_read` are generated columns. The schema has one pending request per loan enforced by a partial unique constraint; renewal history can contain multiple decided requests per loan.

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
- AS-IS/TO-BE and architecture: `System Analyst & Architect Part 2.docx`, checked against backend endpoints and models.
- ERD: `backend/accounts/models.py`, `backend/library/models.py`, `backend/renewals/models.py`, `backend/notifications/models.py` and migrations.
