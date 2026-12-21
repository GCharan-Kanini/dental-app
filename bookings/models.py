from django.db import models
from django.db.models import Q
from django.utils import timezone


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


class ConsentRecord(models.Model):
    """A patient's current consent for one reminder channel.

    One row per patient and channel; recording again replaces the state and
    the time. A channel with no row has no consent.
    """

    class Channel(models.TextChoices):
        EMAIL = "email", "Email"
        SMS = "sms", "SMS"

    patient = models.ForeignKey(Patient, on_delete=models.PROTECT, related_name="consents")
    channel = models.CharField(max_length=10, choices=Channel.choices)
    given = models.BooleanField()
    recorded_at = models.DateTimeField(default=timezone.now)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=Q(channel__in=["email", "sms"]), name="consent_channel_allowed"),
            models.UniqueConstraint(fields=["patient", "channel"], name="consent_one_per_patient_channel"),
        ]

    def save(self, *args, **kwargs):
        # Refuse an unknown channel before storing.
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.patient} {self.channel}: {'given' if self.given else 'not given'}"
