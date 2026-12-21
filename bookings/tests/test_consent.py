from datetime import datetime, timedelta, timezone

import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.utils import timezone as dj_timezone

from bookings.consent import consented_channels, record_consent
from bookings.models import Appointment, ConsentRecord, Patient, Slot

pytestmark = pytest.mark.django_db


@pytest.fixture
def patient():
    patient = Patient.objects.create(name="Grace Hopper")
    Appointment.objects.create(patient=patient, slot=Slot.objects.create(starts_at=datetime(2030, 1, 1, 9, tzinfo=timezone.utc)))
    return patient


def test_recorded_email_consent_shows_patient_channel_state_and_time(patient):
    before = dj_timezone.now()
    record_consent(patient, "email", True)

    stored = ConsentRecord.objects.get()
    assert stored.patient == patient
    assert stored.channel == "email"
    assert stored.given is True
    assert before <= stored.recorded_at <= dj_timezone.now()


def test_recording_again_replaces_state_and_time(patient):
    first = datetime(2030, 1, 1, tzinfo=timezone.utc)
    record_consent(patient, "sms", True, now=first)
    record_consent(patient, "sms", False, now=first + timedelta(days=1))

    stored = ConsentRecord.objects.get()
    assert stored.given is False
    assert stored.recorded_at == first + timedelta(days=1)


def test_channels_are_recorded_separately(patient):
    record_consent(patient, "email", True)
    record_consent(patient, "sms", False)
    assert consented_channels(patient) == {"email"}
    assert ConsentRecord.objects.count() == 2


def test_unknown_channel_is_refused(patient):
    with pytest.raises(ValueError):
        record_consent(patient, "fax", True)
    with pytest.raises(ValidationError):
        ConsentRecord.objects.create(patient=patient, channel="fax", given=True)
    assert ConsentRecord.objects.count() == 0


def test_database_allows_one_row_per_patient_and_channel(patient):
    record_consent(patient, "email", True)
    with pytest.raises(IntegrityError), transaction.atomic():
        ConsentRecord.objects.bulk_create([ConsentRecord(patient=patient, channel="email", given=False)])
