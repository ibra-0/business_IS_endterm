# SQL verification evidence

Executed against PostgreSQL 18 in the local Docker Compose demo environment after `seed_demo`.

| Business question | Observed result |
|---|---:|
| Renewal requests by status | 30 APPROVED, 30 DECLINED, 30 PENDING |
| Total and open loans | 120 total, 110 open |
| Pending renewal backlog | 30 |
| Approved renewal count | 30 |
| Overdue open loans | 10 |
| Open loans due within 7 days | 24 |

The SQL statements are in `project_queries.sql`. Dates are evaluated using the database server's `CURRENT_DATE`; the overdue and due-soon figures can change on another run date. The first exploratory query used a guessed `returned_on` column and failed; schema inspection showed the real fields are `returned_at` and `current_due_date`, used in the verified queries.

Seed totals observed separately: users 22, books 120, loans 120, renewal requests 90, decision logs 60, notifications 60. The CSV's 1,000 records are synthetic AI-modeling examples and are separate from the 120 database loan rows.
