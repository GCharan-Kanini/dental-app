from datetime import datetime, timezone

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

from bookings.consent import record_consent
from bookings.models import Appointment, DeliveryAttempt, Patient, Slot
from bookings.reminders import send_reminder

pytestmark = pytest.mark.django_db


class SpySender:
    def __init__(self, sent):
        self.sent = sent

    def send(self, appointment, channel):
        self.sent.append(channel)


def make_appointment(email="ada@example.com", mobile="+447700900123"):
    patient = Patient.objects.create(name="Ada Lovelace", email=email, mobile=mobile)
    slot = Slot.objects.create(starts_at=datetime(2030, 1, 1, 9, tzinfo=timezone.utc))
    return Appointment.objects.create(patient=patient, slot=slot)


def run(appt):
    sent = []
    used = send_reminder(appt.pk, senders={"email": SpySender(sent), "sms": SpySender(sent)})
    return used, sent


def skips(appt):
    return {
        d.channel: d.reason
        for d in DeliveryAttempt.objects.filter(appointment=appt, outcome="skipped")
    }


def consent_both(appt):
    record_consent(appt.patient, "email", True)
    record_consent(appt.patient, "sms", True)


def test_ac1_both_contacts_present_sends_both_and_records_no_skip():
    appt = make_appointment()
    consent_both(appt)
    used, sent = run(appt)
    assert used == ["email", "sms"]
    assert sent == ["email", "sms"]
    assert skips(appt) == {}


@pytest.mark.parametrize("email", ["", "   "])
def test_ac2_missing_email_is_skipped_with_reason(email):
    appt = make_appointment(email=email)
    record_consent(appt.patient, "email", True)
    used, sent = run(appt)
    assert used == [] and sent == []
    row = DeliveryAttempt.objects.get(appointment=appt, channel="email")
    assert (row.outcome, row.reason, row.attempt_count) == ("skipped", "no email address recorded", 0)


@pytest.mark.parametrize("mobile", ["abc", "12345", "+44 (0) abc"])
def test_ac3_unusable_mobile_is_skipped_with_reason(mobile):
    appt = make_appointment(mobile=mobile)
    record_consent(appt.patient, "sms", True)
    used, sent = run(appt)
    assert used == [] and sent == []
    assert skips(appt) == {"sms": "mobile number unusable"}


def test_ac4_missing_mobile_skips_only_sms():
    appt = make_appointment(mobile="")
    consent_both(appt)
    used, sent = run(appt)
    assert used == ["email"] and sent == ["email"]
    assert DeliveryAttempt.objects.get(appointment=appt, channel="email").outcome == "sent"
    assert skips(appt) == {"sms": "no mobile number recorded"}


def test_both_contacts_bad_skips_both_with_own_reason():
    appt = make_appointment(email="not-an-email", mobile="")
    consent_both(appt)
    used, sent = run(appt)
    assert used == [] and sent == []
    assert skips(appt) == {"email": "email address unusable", "sms": "no mobile number recorded"}


def test_channel_without_consent_is_neither_sent_nor_logged():
    appt = make_appointment(email="", mobile="abc")
    record_consent(appt.patient, "email", False)
    used, sent = run(appt)
    assert used == [] and sent == []
    assert not DeliveryAttempt.objects.filter(appointment=appt).exists()


def test_staff_see_skip_reason_on_the_appointment_record(client):
    appt = make_appointment(mobile="abc")
    record_consent(appt.patient, "sms", True)
    run(appt)
    staff = get_user_model().objects.create_superuser("staff", "s@example.com", "pw")
    client.force_login(staff)
    page = client.get(reverse("admin:bookings_appointment_change", args=[appt.pk])).content.decode()
    assert "Skipped" in page and "SMS" in page and "mobile number unusable" in page
