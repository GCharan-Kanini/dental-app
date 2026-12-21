from django.db import migrations, models
from django.db.models import Q

ALLOWED = ["booked", "confirmed", "cancelled", "moved"]


def keep_existing_appointments(apps, schema_editor):
    """Appointments stored before reminders keep their patient and slot.

    Their status is booked. Only rows whose status is not one of the four
    allowed values are touched, so nothing else about a row changes.
    """
    Appointment = apps.get_model("bookings", "Appointment")
    Appointment.objects.exclude(status__in=ALLOWED).update(status="booked")


class Migration(migrations.Migration):
    dependencies = [("bookings", "0001_initial")]

    operations = [
        migrations.AddField(
            model_name="appointment",
            name="status",
            field=models.CharField(
                choices=[("booked", "Booked"), ("confirmed", "Confirmed"), ("cancelled", "Cancelled"), ("moved", "Moved")],
                default="booked",
                max_length=10,
            ),
        ),
        migrations.RunPython(keep_existing_appointments, migrations.RunPython.noop),
        migrations.AddConstraint(
            model_name="appointment",
            constraint=models.CheckConstraint(condition=Q(status__in=ALLOWED), name="appointment_status_allowed"),
        ),
        migrations.AddConstraint(
            model_name="appointment",
            constraint=models.UniqueConstraint(
                fields=["slot"], condition=~Q(status="cancelled"), name="appointment_one_live_per_slot"
            ),
        ),
    ]
