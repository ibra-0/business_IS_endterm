from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("renewals", "0002_remove_renewalrequest_one_pending_renewal_per_loan_and_more"),
    ]

    operations = [
        migrations.AlterField(
            model_name="renewalrequest",
            name="requested_due_date",
            field=models.DateField(),
        ),
    ]
