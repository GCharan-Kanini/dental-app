from datetime import datetime, timezone

import pytest

from bookings.consent import record_consent
from bookings.models import Appointment, Patient, Slot
from bookings.services import send_reminder

pytestmark = pytest.mark.django_db


class SpySender:
    def __init__(self, sent):
        self.sent = sent

    def send(self, appointment, channel):
        self.sent.append((appointment.pk, channel))


@pytest.fixture
def appointment():
    slot = Slot.objects.create(starts_at=datetime(2030, 1, 1, 9, tzinfo=timezone.utc))
    return Appointment.objects.create(patient=Patient.objects.create(name="Grace Hopper", email="grace@example.com", mobile="+447700900123"), slot=slot)


def send(appointment):
    sent = []
    senders = {"email": SpySender(sent), "sms": SpySender(sent)}
    used = send_reminder(appointment.pk, senders=senders)
    return used, sent


def test_email_given_and_sms_not_given_sends_email_only(appointment):
    record_consent(appointment.patient, "email", True)
    record_consent(appointment.patient, "sms", False)
    used, sent = send(appointment)
    assert used == ["email"]
    assert sent == [(appointment.pk, "email")]


def test_sms_given_then_withdrawn_before_send_sends_no_sms(appointment):
    record_consent(appointment.patient, "sms", True)
    record_consent(appointment.patient, "sms", False)
    used, sent = send(appointment)
    assert used == [] and sent == []


def test_consent_given_after_booking_is_used_at_send_time(appointment):
    record_consent(appointment.patient, "sms", True)
    used, sent = send(appointment)
    assert sent == [(appointment.pk, "sms")]


def test_no_consent_recorded_sends_nothing(appointment):
    used, sent = send(appointment)
    assert used == [] and sent == []


def test_missing_record_for_one_channel_is_not_used(appointment):
    record_consent(appointment.patient, "email", True)
    used, sent = send(appointment)
    assert sent == [(appointment.pk, "email")]


def test_both_channels_given_sends_on_both(appointment):
    record_consent(appointment.patient, "email", True)
    record_consent(appointment.patient, "sms", True)
    used, _ = send(appointment)
    assert used == ["email", "sms"]


def test_default_senders_send_email_only_when_consented(appointment, mailoutbox):
    record_consent(appointment.patient, "email", True)
    record_consent(appointment.patient, "sms", False)
    assert send_reminder(appointment.pk) == ["email"]
    assert len(mailoutbox) == 1
