from django.conf import settings
from django.db import models
from django.utils import timezone

from library.models import Loan


class RenewalRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        APPROVED = "APPROVED", "Approved"
        DECLINED = "DECLINED", "Declined"

    loan = models.ForeignKey(Loan, on_delete=models.PROTECT)
    requested_due_date = models.DateField()
    requested_at = models.DateTimeField(default=timezone.now, db_column="created_at")
    status = models.CharField(max_length=8, choices=Status.choices, default=Status.PENDING)
    decline_reason = models.TextField(blank=True)
    decided_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "renewal_requests"
        constraints = [
            models.UniqueConstraint(
                fields=["loan"], condition=models.Q(status="PENDING"), name="one_pending_renewal_per_loan"
            ),
        ]
        indexes = [
            models.Index(
                fields=["status", "requested_due_date", "requested_at", "id"],
                condition=models.Q(status="PENDING"),
                name="pending_renewal_queue_idx",
            ),
        ]


class DecisionLog(models.Model):
    request = models.OneToOneField(RenewalRequest, on_delete=models.PROTECT, related_name="decision")
    reviewer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    decided_at = models.DateTimeField(default=timezone.now, db_column="created_at")
    previous_due_date = models.DateField()
    new_due_date = models.DateField(null=True, blank=True)
    reason = models.TextField(blank=True)
    decision = models.GeneratedField(
        expression=models.Case(
            models.When(new_due_date__isnull=True, then=models.Value("DECLINED")),
            default=models.Value("APPROVED"),
        ),
        output_field=models.CharField(max_length=8),
        db_persist=True,
    )

    class Meta:
        db_table = "decision_logs"
