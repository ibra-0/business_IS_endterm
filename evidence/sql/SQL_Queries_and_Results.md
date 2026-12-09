# SQL verification evidence

Executed on 2026-12-10 against PostgreSQL 18 in the local Docker Compose demo environment after `seed_demo`.

| Business question | Observed result |
|---|---:|
| Renewal requests by status | 30 APPROVED, 30 DECLINED, 30 PENDING |
| Total and open loans | 120 total, 110 open |
| Pending renewal backlog | 30 |
| Approved renewal count | 30 |
| Overdue open loans | 10 |
| Open loans due within 7 days | 24 |

The SQL statements are in `project_queries.sql`. Date-based queries explicitly use the Asia/Almaty local date, matching Django's `timezone.localdate()` and the analytics API. Counts can change on another run date. Queries use the PostgreSQL columns `returned_at` and `current_due_date`.

Seed totals observed separately: users 22, books 120, loans 120, renewal requests 90, decision logs 60, notifications 60. The CSV's 1,000 records are synthetic AI-modeling examples and are separate from the 120 database loan rows.
