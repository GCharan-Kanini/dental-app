import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    """Appointments as they were stored before reminders: patient and slot only."""

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Patient",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=200)),
            ],
        ),
        migrations.CreateModel(
            name="Slot",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("starts_at", models.DateTimeField(unique=True)),
            ],
            options={"ordering": ["starts_at"]},
        ),
        migrations.CreateModel(
            name="Appointment",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                (
                    "patient",
                    models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="appointments", to="bookings.patient"),
                ),
                (
                    "slot",
                    models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="appointments", to="bookings.slot"),
                ),
            ],
        ),
    ]
