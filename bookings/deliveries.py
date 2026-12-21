"""Check a channel's contact, deliver with bounded retries and log the outcome."""
import re
from typing import Optional, Tuple

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import IntegrityError, transaction
from django.utils import timezone

from .models import ConsentRecord, DeliveryAttempt, ReminderClaim

_MOBILE = re.compile(r"^\+?\d{7,15}$")


def max_retries() -> int:
    return int(getattr(settings, "REMINDER_MAX_RETRIES", 3))


def skip_reason(patient, channel: str) -> Optional[str]:
    """Why the channel cannot be used for this patient, or None when its contact is usable."""
    if channel == ConsentRecord.Channel.EMAIL:
        address = (patient.email or "").strip()
        if not address:
            return "no email address recorded"
        try:
            validate_email(address)
        except ValidationError:
            return "email address unusable"
        return None
    number = re.sub(r"[ \-().]", "", patient.mobile or "")
    if not number:
        return "no mobile number recorded"
    if not _MOBILE.match(number):
        return "mobile number unusable"
    return None


def already_sent(appointment, channel: str) -> bool:
    return DeliveryAttempt.objects.filter(
        appointment=appointment, channel=channel, outcome=DeliveryAttempt.Outcome.SENT
    ).exists()


def claim_channel(appointment, channel: str) -> bool:
    """Take the one reminder of this appointment and channel; False when it is already taken."""
    try:
        with transaction.atomic():
            ReminderClaim.objects.create(appointment=appointment, channel=channel)
    except IntegrityError:
        return False
    return True


def release_channel(appointment, channel: str) -> None:
    """Give the claim back after a failed delivery so a later run can try again."""
    ReminderClaim.objects.filter(appointment=appointment, channel=channel).delete()


def log_outcome(appointment, channel: str, outcome: str, reason: str, attempt_count: int) -> DeliveryAttempt:
    entry, _ = DeliveryAttempt.objects.update_or_create(
        appointment=appointment,
        channel=channel,
        defaults={
            "outcome": outcome,
            "reason": reason,
            "attempt_count": attempt_count,
            "attempted_at": timezone.now(),
        },
    )
    return entry


def deliver(appointment, channel: str, sender) -> DeliveryAttempt:
    """Send with up to max_retries automatic retries and log the final outcome.

    Nothing is logged as failed until the last attempt has failed.
    """
    attempts = 0
    reason = ""
    for _ in range(1 + max(max_retries(), 0)):
        attempts += 1
        try:
            sender.send(appointment, channel)
        except Exception as exc:  # any delivery error counts as a failed attempt
            reason = f"{type(exc).__name__}: {exc}"
            continue
        return log_outcome(appointment, channel, DeliveryAttempt.Outcome.SENT, "", attempts)
    return log_outcome(appointment, channel, DeliveryAttempt.Outcome.FAILED, reason, attempts)
