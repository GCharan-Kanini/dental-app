from datetime import datetime, timezone

import pytest
from django.db import IntegrityError, transaction

from bookings.consent import record_consent
from bookings.models import Appointment, DeliveryAttempt, Patient, ReminderClaim, Slot
from bookings.reminders import send_reminder

pytestmark = pytest.mark.django_db


class SpySender:
    def __init__(self, sent):
        self.sent = sent

    def send(self, appointment, channel):
        self.sent.append((appointment.pk, channel))


def make_appointment(patient=None, hour=9):
    patient = patient or Patient.objects.create(name="Ada Lovelace", email="ada@example.com", mobile="+447700900123")
    slot = Slot.objects.create(starts_at=datetime(2030, 1, 1, hour, tzinfo=timezone.utc))
    return Appointment.objects.create(patient=patient, slot=slot)


def run(appt, sent):
    return send_reminder(appt.pk, senders={"email": SpySender(sent), "sms": SpySender(sent)})


def test_ac1_second_run_sends_no_second_email():
    appt = make_appointment()
    record_consent(appt.patient, "email", True)
    sent = []
    assert run(appt, sent) == ["email"]
    assert run(appt, sent) == []
    assert run(appt, sent) == []
    assert sent == [(appt.pk, "email")]
    assert DeliveryAttempt.objects.filter(appointment=appt, channel="email", outcome="sent").count() == 1


def test_ac2_other_channel_still_gets_its_single_reminder():
    appt = make_appointment()
    record_consent(appt.patient, "email", True)
    sent = []
    run(appt, sent)  # email only: sms not consented yet
    record_consent(appt.patient, "sms", True)
    assert run(appt, sent) == ["sms"]
    assert run(appt, sent) == []
    assert sent == [(appt.pk, "email"), (appt.pk, "sms")]


def test_ac3_store_accepts_only_one_claim_per_appointment_and_channel():
    appt = make_appointment()
    ReminderClaim.objects.create(appointment=appt, channel="email")
    with pytest.raises(IntegrityError), transaction.atomic():
        ReminderClaim.objects.create(appointment=appt, channel="email")
    ReminderClaim.objects.create(appointment=appt, channel="sms")
    assert ReminderClaim.objects.filter(appointment=appt).count() == 2


def test_ac3_overlapping_run_does_not_send_a_second_time():
    appt = make_appointment()
    record_consent(appt.patient, "email", True)
    sent = []

    class OverlappingSender(SpySender):
        def send(self, appointment, channel):
            super().send(appointment, channel)
            # A second run starts while the first is still sending.
            assert send_reminder(appt.pk, senders={"email": SpySender(sent), "sms": SpySender(sent)}) == []

    assert send_reminder(appt.pk, senders={"email": OverlappingSender(sent), "sms": SpySender(sent)}) == ["email"]
    assert sent == [(appt.pk, "email")]
    assert ReminderClaim.objects.filter(appointment=appt, channel="email").count() == 1


def test_claim_held_by_another_run_blocks_sending():
    appt = make_appointment()
    record_consent(appt.patient, "email", True)
    ReminderClaim.objects.create(appointment=appt, channel="email")
    sent = []
    assert run(appt, sent) == []
    assert sent == []


def test_ac4_two_appointments_of_one_patient_each_get_one_sms():
    first = make_appointment(hour=9)
    second = make_appointment(patient=first.patient, hour=10)
    record_consent(first.patient, "sms", True)
    sent = []
    assert run(first, sent) == ["sms"]
    assert run(second, sent) == ["sms"]
    assert run(first, sent) == []
    assert sent == [(first.pk, "sms"), (second.pk, "sms")]


def test_failed_delivery_releases_the_claim_so_a_later_run_can_send(settings):
    settings.REMINDER_MAX_RETRIES = 0
    appt = make_appointment()
    record_consent(appt.patient, "email", True)

    class Down:
        def send(self, appointment, channel):
            raise ConnectionError("smtp down")

    assert send_reminder(appt.pk, senders={"email": Down(), "sms": Down()}) == []
    assert not ReminderClaim.objects.filter(appointment=appt).exists()
    sent = []
    assert run(appt, sent) == ["email"]
    assert run(appt, sent) == []
    assert sent == [(appt.pk, "email")]
