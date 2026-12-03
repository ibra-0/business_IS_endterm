from django.conf import settings
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.exceptions import APIException, ValidationError

from library.models import Loan
from notifications.models import Notification
from renewals.models import DecisionLog, RenewalRequest


class Conflict(APIException):
    status_code = 409


@transaction.atomic
def submit_renewal(reader, loan_id):
    loan = get_object_or_404(Loan.objects.select_for_update(), pk=loan_id, reader=reader)
    if loan.returned_on is not None:
        raise ValidationError({"loan": "This loan is closed."})
    if timezone.localdate() >= loan.due_date:
        raise ValidationError({"loan": "Requests must be submitted before the due date."})
    if RenewalRequest.objects.filter(loan=loan, status=RenewalRequest.Status.PENDING).exists():
        raise Conflict("This loan already has a pending renewal request.")
    check_renewal_limit(loan)
    return RenewalRequest.objects.create(loan=loan, requested_due_date=loan.due_date)


def check_renewal_limit(loan):
    limit = settings.LIBRARY_MAX_RENEWALS
    if limit is not None and loan.renewal_count >= limit:
        raise ValidationError({"loan": "This loan has reached the renewal limit."})


@transaction.atomic
def decide_renewal(request_id, reviewer, decision, new_due_date=None, reason=""):
    renewal = get_object_or_404(RenewalRequest, pk=request_id)
    # Take the loan lock first, matching the submission path.
    loan = Loan.objects.select_for_update().get(pk=renewal.loan_id)
    renewal.refresh_from_db()
    if renewal.status != RenewalRequest.Status.PENDING:
        raise Conflict("This renewal request already has a decision.")

    previous_due_date = loan.due_date
    if decision == RenewalRequest.Status.APPROVED:
        if loan.returned_on is not None:
            raise ValidationError({"loan": "This loan is closed."})
        check_renewal_limit(loan)
        if new_due_date is None or new_due_date <= previous_due_date:
            raise ValidationError({"new_due_date": "Enter a date later than the current due date."})
        extension_days = settings.LIBRARY_MAX_EXTENSION_DAYS
        if extension_days is not None and (new_due_date - previous_due_date).days > extension_days:
            raise ValidationError({"new_due_date": "The requested date exceeds the extension limit."})
        loan.due_date = new_due_date
        loan.renewal_count += 1
        loan.save(update_fields=["due_date", "renewal_count"])
        message = f"Renewal approved. New due date: {new_due_date.isoformat()}."
    else:
        if decision != RenewalRequest.Status.DECLINED or not reason.strip():
            raise ValidationError({"reason": "A decline requires a reason."})
        new_due_date = None
        message = f"Renewal declined. Reason: {reason}"

    renewal.status = decision
    renewal.decided_at = timezone.now()
    renewal.decline_reason = reason if decision == RenewalRequest.Status.DECLINED else ""
    renewal.save(update_fields=["status", "decided_at", "decline_reason"])
    DecisionLog.objects.create(
        request=renewal, reviewer=reviewer, previous_due_date=previous_due_date,
        new_due_date=new_due_date, reason=reason, decided_at=renewal.decided_at,
    )
    Notification.objects.create(recipient_id=loan.reader_id, request=renewal, message=message)
    return renewal
