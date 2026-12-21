from django.db import models
from django.db.models import Q


class Patient(models.Model):
    name = models.CharField(max_length=200)

    def __str__(self):
        return self.name


class Slot(models.Model):
    starts_at = models.DateTimeField(unique=True)

    class Meta:
        ordering = ["starts_at"]

    def __str__(self):
        return self.starts_at.strftime("%Y-%m-%d %H:%M")


class Appointment(models.Model):
    """One appointment: its patient, time slot and status.

    This table is the booking records that staff use. Every status change
    from a reminder response is written here and nowhere else.
    """

    class Status(models.TextChoices):
        BOOKED = "booked", "Booked"
        CONFIRMED = "confirmed", "Confirmed"
        CANCELLED = "cancelled", "Cancelled"
        MOVED = "moved", "Moved"

    patient = models.ForeignKey(Patient, on_delete=models.PROTECT, related_name="appointments")
    slot = models.ForeignKey(Slot, on_delete=models.PROTECT, related_name="appointments")
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.BOOKED)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(status__in=["booked", "confirmed", "cancelled", "moved"]),
                name="appointment_status_allowed",
            ),
            # A slot holds one live appointment; a cancelled one releases it.
            models.UniqueConstraint(
                fields=["slot"],
                condition=~Q(status="cancelled"),
                name="appointment_one_live_per_slot",
            ),
        ]

    def save(self, *args, **kwargs):
        # Refuse any status other than the four allowed ones before storing.
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.patient} @ {self.slot} ({self.status})"
