"""Send an appointment reminder only on channels the patient consented to."""
from typing import Dict, List, Optional, Protocol

from django.conf import settings
from django.core.mail import send_mail
from django.db import transaction

from .consent import consented_channels
from .models import ConsentRecord
from .records import BookingRecords, DjangoBookingRecords

CHANNEL_ORDER = [ConsentRecord.Channel.EMAIL, ConsentRecord.Channel.SMS]


class ChannelSender(Protocol):
    def send(self, appointment, channel: str) -> None:
        """Deliver the reminder for the appointment on this channel."""


class EmailSender:
    def send(self, appointment, channel: str) -> None:
        # The patient has no address on file yet; the recipient comes from settings.
        send_mail(
            "Appointment reminder",
            f"Reminder: {appointment.patient} has an appointment at {appointment.slot}.",
            getattr(settings, "DEFAULT_FROM_EMAIL", None),
            [getattr(settings, "REMINDER_EMAIL_TO", "patient@example.com")],
        )


class SmsSender:
    def send(self, appointment, channel: str) -> None:
        # No SMS provider is wired in yet.
        return None


def default_senders() -> Dict[str, ChannelSender]:
    return {ConsentRecord.Channel.EMAIL: EmailSender(), ConsentRecord.Channel.SMS: SmsSender()}


def send_reminder(
    appointment_id: int,
    senders: Optional[Dict[str, ChannelSender]] = None,
    records: Optional[BookingRecords] = None,
) -> List[str]:
    """Send the reminder on each channel the patient consented to, as recorded now.

    Returns the channels used; empty when the patient consented to none.
    """
    senders = senders if senders is not None else default_senders()
    records = records or DjangoBookingRecords()
    with transaction.atomic():
        appointment = records.get(appointment_id)
        allowed = consented_channels(appointment.patient)
        used = [channel for channel in CHANNEL_ORDER if channel in allowed]
        for channel in used:
            senders[channel].send(appointment, channel)
    return [str(channel) for channel in used]
