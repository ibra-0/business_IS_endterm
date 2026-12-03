from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class User(AbstractUser):
    class Role(models.TextChoices):
        READER = "READER", "Reader"
        LIBRARIAN = "LIBRARIAN", "Librarian"
        ADMIN = "ADMIN", "Admin"
        ANALYST = "ANALYST", "Analyst"

    full_name = models.CharField(max_length=301, blank=True)
    email = models.EmailField(unique=True, blank=True, null=True)
    date_joined = models.DateTimeField(default=timezone.now, db_column="created_at")
    role = models.CharField(max_length=12, choices=Role.choices, default=Role.READER)

    class Meta:
        db_table = "users"

    def save(self, *args, **kwargs):
        self.email = self.email or None
        super().save(*args, **kwargs)

    def get_full_name(self):
        return self.full_name or super().get_full_name()
