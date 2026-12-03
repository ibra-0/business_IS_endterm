from datetime import timedelta

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from accounts.models import User
from library.models import Book, Loan
from renewals.models import RenewalRequest
from renewals.services import decide_renewal, submit_renewal


class Command(BaseCommand):
    help = "Create a synthetic demo dataset with 120 loans and representative renewal outcomes."

    def add_arguments(self, parser):
        parser.add_argument("--password", required=True, help="Initial password for new demo accounts.")

    @transaction.atomic
    def handle(self, *args, **options):
        password = options["password"]
        librarian = self.demo_user("demo.librarian", User.Role.LIBRARIAN, password)
        User.objects.select_for_update().get(pk=librarian.pk)
        self.demo_user("demo.analyst", User.Role.ANALYST, password)
        readers = [
            self.demo_user(f"demo.reader{i:02}", User.Role.READER, password)
            for i in range(1, 21)
        ]
        now = timezone.now()
        today = timezone.localdate(now)
        for number in range(1, 121):
            self.seed_loan(number, readers[(number - 1) % len(readers)], librarian, now, today)
        self.stdout.write(self.style.SUCCESS("Demo dataset ready: 120 synthetic loans."))

    def demo_user(self, username, role, password):
        user, created = User.objects.get_or_create(username=username, defaults={"role": role})
        if user.role != role or (not created and user.email != f"{username}@example.invalid"):
            raise CommandError(f"Demo username is already in use: {username}")
        if created:
            user.full_name = username.replace(".", " ").title()
            user.email = f"{username}@example.invalid"
            user.set_password(password)
            user.save(update_fields=["email", "full_name", "password"])
        return user

    def seed_loan(self, number, reader, librarian, now, today):
        book, _ = Book.objects.get_or_create(
            title=f"Synthetic Library Book {number:03}", author="Synthetic Author",
            defaults={
                "category": Book.Category.values[number % len(Book.Category.values)],
                "call_number": f"DEMO {number:03}",
            },
        )
        due_date = today + timedelta(days=1 + number % 20 if number <= 100 else number - 111)
        loan, created = Loan.objects.get_or_create(
            reader=reader, book=book,
            defaults={
                "borrowed_on": today - timedelta(days=30),
                "due_date": due_date,
                "returned_on": today if number > 110 else None,
            },
        )
        if not created or number > 90:
            return
        renewal = submit_renewal(reader, loan.pk)
        renewal.requested_at = now - timedelta(hours=2 + number % 48)
        renewal.save(update_fields=["requested_at"])
        outcome = number % 3
        if outcome == 1:
            decide_renewal(renewal.pk, librarian, RenewalRequest.Status.APPROVED,
                           new_due_date=due_date + timedelta(days=min(14, settings.LIBRARY_MAX_EXTENSION_DAYS or 14)))
        elif outcome == 2:
            decide_renewal(renewal.pk, librarian, RenewalRequest.Status.DECLINED,
                           reason="Synthetic example: the title is reserved.")
