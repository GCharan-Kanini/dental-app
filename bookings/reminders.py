"""Send an appointment reminder only on channels the patient consented to."""
from typing import Dict, List, Optional, Protocol

from django.conf import settings
from django.core.mail import send_mail
from django.db import transaction

from .consent import consented_channels
from .deliveries import already_sent, claim_channel, deliver, log_outcome, release_channel, skip_reason
from .models import ConsentRecord, DeliveryAttempt
from .records import BookingRecords, DjangoBookingRecords

CHANNEL_ORDER = [ConsentRecord.Channel.EMAIL, ConsentRecord.Channel.SMS]


class ChannelSender(Protocol):
    def send(self, appointment, channel: str) -> None:
        """Deliver the reminder for the appointment on this channel."""


class EmailSender:
    def send(self, appointment, channel: str) -> None:
        recipient = appointment.patient.email.strip()
        send_mail(
            "Appointment reminder",
            f"Reminder: {appointment.patient} has an appointment at {appointment.slot}.",
            getattr(settings, "DEFAULT_FROM_EMAIL", None),
            [recipient],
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

    Every consented channel gets one delivery log entry: sent (with the attempt
    count including automatic retries), skipped (no usable contact) or failed
    (still failing after the last retry). Returns the channels sent; empty when
    nothing was sent. A channel that already has its reminder is not sent again.
    """
    senders = senders if senders is not None else default_senders()
    records = records or DjangoBookingRecords()
    with transaction.atomic():
        appointment = records.get(appointment_id)
        allowed = consented_channels(appointment.patient)
        sent = []
        for channel in CHANNEL_ORDER:
            if channel not in allowed:
                continue
            if already_sent(appointment, channel):
                continue  # at most one reminder per appointment and channel
            reason = skip_reason(appointment.patient, channel)
            if reason:
                log_outcome(appointment, channel, DeliveryAttempt.Outcome.SKIPPED, reason, 0)
                continue
            if not claim_channel(appointment, channel):
                continue  # another run holds this appointment and channel
            entry = deliver(appointment, channel, senders[channel])
            if entry.outcome == DeliveryAttempt.Outcome.SENT:
                sent.append(str(channel))
            else:
                release_channel(appointment, channel)
    return sent
