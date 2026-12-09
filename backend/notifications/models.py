from django.conf import settings
from django.db import models
from django.utils import timezone

from renewals.models import RenewalRequest


class Notification(models.Model):
    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, db_column="user_id")
    request = models.OneToOneField(RenewalRequest, on_delete=models.PROTECT)
    message = models.CharField(max_length=600)
    created_at = models.DateTimeField(default=timezone.now)
    read_at = models.DateTimeField(null=True, blank=True)

    is_read = models.GeneratedField(
        expression=models.Q(read_at__isnull=False),
        output_field=models.BooleanField(),
        db_persist=True,
    )

    class Meta:
        db_table = "notifications"
