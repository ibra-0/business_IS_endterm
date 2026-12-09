-- Verified against the local PostgreSQL demo seed.
SELECT status, COUNT(*) AS requests
FROM renewal_requests
GROUP BY status
ORDER BY status;

SELECT COUNT(*) AS all_loans,
       COUNT(*) FILTER (WHERE returned_at IS NULL) AS open_loans
FROM loans;

SELECT COUNT(*) AS pending_requests
FROM renewal_requests
WHERE status = 'PENDING';

SELECT COUNT(*) AS approved_requests
FROM renewal_requests
WHERE status = 'APPROVED';

SELECT COUNT(*) AS overdue_open_loans
FROM loans
WHERE returned_at IS NULL
  AND current_due_date < (CURRENT_TIMESTAMP AT TIME ZONE 'Asia/Almaty')::date;

SELECT COUNT(*) AS open_loans_due_within_7_days
FROM loans
WHERE returned_at IS NULL
  AND current_due_date BETWEEN (CURRENT_TIMESTAMP AT TIME ZONE 'Asia/Almaty')::date
                            AND (CURRENT_TIMESTAMP AT TIME ZONE 'Asia/Almaty')::date + 7;
