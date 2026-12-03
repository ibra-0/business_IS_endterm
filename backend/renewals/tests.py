from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from secrets import token_urlsafe
from threading import Barrier
from unittest.mock import patch

from django.db import IntegrityError, close_old_connections, connection, transaction
from django.test import TransactionTestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APITestCase

from accounts.models import User
from library.models import Book, Loan
from notifications.models import Notification
from renewals.models import DecisionLog, RenewalRequest
from renewals.services import Conflict, decide_renewal, submit_renewal


def create_loan(reader, due_date):
    return Loan.objects.create(
        reader=reader,
        book=Book.objects.create(title="Synthetic title"),
        borrowed_on=timezone.localdate() - timedelta(days=30),
        due_date=due_date,
    )


class RenewalAPITests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.password = token_urlsafe(24)
        cls.reader = User.objects.create_user("reader", password=cls.password)
        cls.other_reader = User.objects.create_user("other")
        cls.librarian = User.objects.create_user("librarian", role=User.Role.LIBRARIAN)
        cls.analyst = User.objects.create_user("analyst", role=User.Role.ANALYST)
        cls.today = timezone.localdate()
        cls.due = cls.today + timedelta(days=5)
        cls.loan = create_loan(cls.reader, cls.due)

    def test_jwt_and_open_loan_visibility(self):
        closed = create_loan(self.reader, self.due)
        closed.returned_on = self.today
        closed.save(update_fields=["returned_on"])
        other = create_loan(self.other_reader, self.due)
        self.assertEqual(self.client.get(reverse("loans")).status_code, 401)
        token = self.client.post(reverse("token"), {"username": "reader", "password": self.password})
        self.assertEqual(token.status_code, 200)
        self.assertEqual(self.client.post(reverse("token-refresh"), {"refresh": token.data["refresh"]}).status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token.data['access']}")
        self.assertEqual(self.client.get(reverse("me")).data["role"], "reader")
        result = self.client.get(reverse("loans")).data["results"]
        self.assertEqual([row["id"] for row in result], [self.loan.pk])
        self.assertEqual(result[0]["title"], self.loan.book.title)
        self.assertEqual(result[0]["due_date"], self.due.isoformat())
        self.assertEqual(self.client.get(reverse("loan", args=[other.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse("renewals"), {"loan": other.pk}).status_code, 404)
        self.assertEqual(self.client.get(reverse("staff-queue")).status_code, 403)

    def test_submission_deadline_and_closed_loan_errors(self):
        self.client.force_authenticate(self.reader)
        for days in (0, -1):
            loan = create_loan(self.reader, self.today + timedelta(days=days))
            response = self.client.post(reverse("renewals"), {"loan": loan.pk})
            self.assertEqual(response.status_code, 400)
            self.assertIn("before the due date", str(response.data["loan"]))
        self.loan.returned_on = self.today
        self.loan.save(update_fields=["returned_on"])
        response = self.client.post(reverse("renewals"), {"loan": self.loan.pk})
        self.assertEqual(response.status_code, 400)
        self.assertIn("closed", str(response.data["loan"]))

    def test_duplicate_pending_request_and_database_constraint(self):
        self.client.force_authenticate(self.reader)
        response = self.client.post(reverse("renewals"), {"loan": self.loan.pk})
        self.assertEqual(response.status_code, 201)
        self.assertIsNone(response.data["decision"])
        self.assertEqual(self.client.post(reverse("renewals"), {"loan": self.loan.pk}).status_code, 409)
        with self.assertRaises(IntegrityError), transaction.atomic():
            RenewalRequest.objects.create(loan=self.loan, requested_due_date=self.due)
        self.assertEqual(RenewalRequest.objects.filter(loan=self.loan).count(), 1)

    def test_staff_queue_orders_by_due_date_then_request_time(self):
        first = submit_renewal(self.reader, create_loan(self.reader, self.due).pk)
        second = RenewalRequest.objects.create(loan=self.loan, requested_due_date=self.due)
        urgent = submit_renewal(self.reader, create_loan(self.reader, self.due - timedelta(days=1)).pk)
        decide_renewal(submit_renewal(self.reader, create_loan(self.reader, self.due).pk).pk,
                       self.librarian, RenewalRequest.Status.DECLINED, reason="Reserved")
        self.client.force_authenticate(self.librarian)
        rows = self.client.get(reverse("staff-queue")).data["results"]
        self.assertEqual([row["id"] for row in rows], [urgent.pk, first.pk, second.pk])

    def test_staff_queue_uses_live_due_date_when_submission_snapshot_differs(self):
        request_with_later_snapshot = submit_renewal(self.reader, self.loan.pk)
        early_due = self.due - timedelta(days=2)
        earlier_snapshot = submit_renewal(self.reader, create_loan(self.reader, early_due).pk)
        self.loan.due_date = early_due
        self.loan.save(update_fields=["due_date"])
        self.client.force_authenticate(self.librarian)
        rows = self.client.get(reverse("staff-queue")).data["results"]
        self.assertEqual([row["id"] for row in rows], [request_with_later_snapshot.pk, earlier_snapshot.pk])
        self.assertEqual(rows[0]["current_due_date"], early_due.isoformat())
        self.assertEqual(rows[0]["requested_due_date"], self.due.isoformat())

    def test_approval_history_permissions_and_notification(self):
        renewal = submit_renewal(self.reader, self.loan.pk)
        approve_url = reverse("approve", args=[renewal.pk])
        new_due = self.due + timedelta(days=14)
        payload = {"new_due_date": new_due.isoformat()}
        self.client.force_authenticate(self.other_reader)
        self.assertEqual(self.client.get(reverse("renewal", args=[renewal.pk])).status_code, 404)
        self.assertEqual(self.client.post(approve_url, payload).status_code, 403)
        self.client.force_authenticate(self.librarian)
        self.assertEqual(self.client.post(approve_url, {"new_due_date": self.due}).status_code, 400)
        response = self.client.post(approve_url, payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["status"], "approved")
        self.assertEqual(self.client.post(approve_url, payload).status_code, 409)
        self.loan.refresh_from_db()
        self.assertEqual(self.loan.due_date, new_due)
        self.assertEqual(self.loan.renewal_count, 1)
        log = DecisionLog.objects.get(request=renewal)
        self.assertEqual(log.reviewer, self.librarian)
        self.assertEqual(log.decision, RenewalRequest.Status.APPROVED)
        renewal.refresh_from_db()
        self.assertEqual(renewal.decided_at, log.decided_at)
        self.assertEqual(log.previous_due_date, self.due)
        self.assertEqual(log.new_due_date, new_due)
        self.assertGreaterEqual(log.decided_at, renewal.requested_at)
        self.assertEqual(Notification.objects.filter(request=renewal).count(), 1)
        notice = Notification.objects.get(request=renewal)
        mark_url = reverse("notification-read", args=[notice.pk])
        self.client.force_authenticate(self.other_reader)
        self.assertEqual(self.client.post(mark_url).status_code, 404)
        self.client.force_authenticate(self.reader)
        history = self.client.get(reverse("renewal", args=[renewal.pk])).data
        self.assertEqual(history["decision"]["new_due_date"], new_due.isoformat())
        self.assertEqual(self.client.get(reverse("notifications")).data["results"][0]["id"], notice.pk)
        marked = self.client.post(mark_url).data
        self.assertTrue(marked["is_read"])
        first_read = marked["read_at"]
        self.assertIsNotNone(first_read)
        self.assertEqual(self.client.post(mark_url).data["read_at"], first_read)

    def test_decline_and_read_only_analytics(self):
        renewal = submit_renewal(self.reader, self.loan.pk)
        decline_url = reverse("decline", args=[renewal.pk])
        self.client.force_authenticate(self.librarian)
        self.assertEqual(self.client.post(decline_url, {"reason": "  "}).status_code, 400)
        self.assertEqual(self.client.post(decline_url, {"reason": "Title reserved"}).status_code, 200)
        self.loan.refresh_from_db()
        self.assertEqual(self.loan.due_date, self.due)
        self.assertIsNone(DecisionLog.objects.get(request=renewal).new_due_date)
        self.client.force_authenticate(self.reader)
        self.assertEqual(self.client.get(reverse("renewal-summary")).status_code, 403)
        self.client.force_authenticate(self.analyst)
        self.assertEqual(self.client.post(decline_url, {"reason": "Title reserved"}).status_code, 403)
        facts = self.client.get(reverse("renewal-facts")).data["results"]
        self.assertEqual(facts[0]["status"], "declined")
        self.assertNotIn("reason", facts[0])
        summary = self.client.get(reverse("renewal-summary")).data
        self.assertEqual(summary["declined"], 1)
        self.assertEqual(summary["decline_rate"], 1)
        self.assertEqual(summary["at_risk_open_loans"], 1)
        self.assertEqual(summary["overdue_open_loans"], 0)
        renewal.refresh_from_db()
        self.assertEqual(renewal.decline_reason, "Title reserved")
        self.assertGreaterEqual(summary["average_decision_seconds"], 0)

    def test_notification_failure_rolls_back_both_decisions(self):
        renewal = submit_renewal(self.reader, self.loan.pk)
        decisions = [
            (RenewalRequest.Status.APPROVED, {"new_due_date": self.due + timedelta(days=14)}),
            (RenewalRequest.Status.DECLINED, {"reason": "Title reserved"}),
        ]
        for decision, fields in decisions:
            with self.subTest(decision=decision):
                with patch("renewals.services.Notification.objects.create", side_effect=IntegrityError):
                    with self.assertRaises(IntegrityError):
                        decide_renewal(renewal.pk, self.librarian, decision, **fields)
                renewal.refresh_from_db()
                self.loan.refresh_from_db()
                self.assertEqual(self.loan.due_date, self.due)
                self.assertEqual(self.loan.renewal_count, 0)
                self.assertEqual(renewal.status, RenewalRequest.Status.PENDING)
                self.assertIsNone(renewal.decided_at)
                self.assertEqual(renewal.decline_reason, "")
                self.assertFalse(DecisionLog.objects.filter(request=renewal).exists())
                self.assertFalse(Notification.objects.filter(request=renewal).exists())

    def test_reopened_application_is_allowed_after_decline(self):
        renewal = submit_renewal(self.reader, self.loan.pk)
        decide_renewal(renewal.pk, self.librarian, RenewalRequest.Status.DECLINED, reason="Reserved")
        self.assertEqual(submit_renewal(self.reader, self.loan.pk).status, RenewalRequest.Status.PENDING)


    @override_settings(LIBRARY_MAX_RENEWALS=1, LIBRARY_MAX_EXTENSION_DAYS=7)
    def test_configured_policy_and_due_date_snapshot(self):
        renewal = submit_renewal(self.reader, self.loan.pk)
        self.client.force_authenticate(self.librarian)
        route = reverse("approve", args=[renewal.pk])
        self.assertEqual(self.client.post(route, {"new_due_date": self.due + timedelta(days=8)}).status_code, 400)
        result = self.client.post(route, {"new_due_date": self.due + timedelta(days=7)})
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.data["requested_due_date"], self.due.isoformat())
        self.client.force_authenticate(self.reader)
        self.assertEqual(self.client.post(reverse("renewals"), {"loan": self.loan.pk}).status_code, 400)


class ConcurrentRenewalTests(TransactionTestCase):
    def setUp(self):
        self.reader = User.objects.create_user("concurrent-reader")
        self.librarian = User.objects.create_user("concurrent-librarian", role=User.Role.LIBRARIAN)
        self.loan = create_loan(self.reader, timezone.localdate() + timedelta(days=5))

    def race(self, operations):
        barrier = Barrier(len(operations), timeout=10)

        def run(operation):
            close_old_connections()
            try:
                barrier.wait()
                operation()
                return "saved"
            except Conflict:
                return "conflict"
            finally:
                connection.close()

        with ThreadPoolExecutor(max_workers=len(operations)) as pool:
            self.assertCountEqual(list(pool.map(run, operations)), ["saved", "conflict"])

    def test_two_submissions_create_one_request(self):
        def submit():
            submit_renewal(self.reader, self.loan.pk)

        self.race([submit, submit])
        self.assertEqual(RenewalRequest.objects.filter(loan=self.loan).count(), 1)

    def test_approval_racing_decline_creates_one_consistent_decision(self):
        renewal = submit_renewal(self.reader, self.loan.pk)
        old_due = self.loan.due_date
        new_due = old_due + timedelta(days=14)

        def approve():
            decide_renewal(renewal.pk, self.librarian, RenewalRequest.Status.APPROVED, new_due_date=new_due)

        def decline():
            decide_renewal(renewal.pk, self.librarian, RenewalRequest.Status.DECLINED, reason="Reserved")

        self.race([approve, decline])
        renewal.refresh_from_db()
        self.loan.refresh_from_db()
        log = DecisionLog.objects.get(request=renewal)
        self.assertEqual(Notification.objects.filter(request=renewal).count(), 1)
        self.assertEqual(log.previous_due_date, old_due)
        self.assertEqual(self.loan.due_date, log.new_due_date or old_due)
        self.assertEqual(renewal.status == RenewalRequest.Status.APPROVED, log.new_due_date == new_due)
