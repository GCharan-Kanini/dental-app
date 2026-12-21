"""Record and read a patient's consent per reminder channel."""
from datetime import datetime
from typing import Optional, Set

from django.utils import timezone

from .models import ConsentRecord


def record_consent(patient, channel: str, given: bool, now: Optional[datetime] = None) -> ConsentRecord:
    """Store the patient's consent state for a channel with the time it was recorded."""
    if channel not in ConsentRecord.Channel.values:
        raise ValueError(f"Unknown reminder channel: {channel!r}")
    record, _ = ConsentRecord.objects.update_or_create(
        patient=patient,
        channel=channel,
        defaults={"given": given, "recorded_at": now or timezone.now()},
    )
    return record


def consented_channels(patient) -> Set[str]:
    """Channels whose recorded consent is given now; a channel with no record is not included."""
    return set(ConsentRecord.objects.filter(patient=patient, given=True).values_list("channel", flat=True))
