from django.conf import settings
from django.db import models


class Book(models.Model):
    class Category(models.TextChoices):
        TEXTBOOK = "TEXTBOOK", "Textbook"
        SCIENTIFIC = "SCIENTIFIC", "Scientific"
        FICTION = "FICTION", "Fiction"

    title = models.CharField(max_length=255)
    author = models.CharField(max_length=255, blank=True)
    isbn = models.CharField(max_length=13, blank=True)
    category = models.CharField(max_length=10, choices=Category.choices, blank=True)
    call_number = models.CharField(max_length=80, blank=True)

    class Meta:
        db_table = "books"


class Loan(models.Model):
    reader = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    book = models.ForeignKey(Book, on_delete=models.PROTECT)
    borrowed_on = models.DateField(db_column="borrowed_at")
    due_date = models.DateField(db_column="current_due_date")
    returned_on = models.DateField(null=True, blank=True, db_column="returned_at")
    status = models.GeneratedField(
        expression=models.Case(
            models.When(returned_on__isnull=True, then=models.Value("OPEN")),
            default=models.Value("CLOSED"),
        ),
        output_field=models.CharField(max_length=6),
        db_persist=True,
    )
    renewal_count = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = "loans"
        indexes = [models.Index(fields=["reader", "returned_on", "due_date"])]
