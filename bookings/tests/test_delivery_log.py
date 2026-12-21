from datetime import datetime, timezone

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

from bookings.consent import record_consent
from bookings.models import Appointment, DeliveryAttempt, Patient, Slot
from bookings.reminders import send_reminder

pytestmark = pytest.mark.django_db


class OkSender:
    def send(self, appointment, channel):
        pass


class FlakySender:
    """Fails the first `failures` calls, then succeeds."""

    def __init__(self, failures):
        self.failures = failures
        self.calls = 0

    def send(self, appointment, channel):
        self.calls += 1
        if self.calls <= self.failures:
            raise ConnectionError("smtp down")


class DownSender(FlakySender):
    def __init__(self, on_call=None):
        super().__init__(failures=10**6)
        self.on_call = on_call

    def send(self, appointment, channel):
        if self.on_call:
            self.on_call()
        super().send(appointment, channel)


def make_appointment(email="ada@example.com", mobile="+447700900123"):
    patient = Patient.objects.create(name="Ada Lovelace", email=email, mobile=mobile)
    slot = Slot.objects.create(starts_at=datetime(2030, 1, 1, 9, tzinfo=timezone.utc))
    return Appointment.objects.create(patient=patient, slot=slot)


def entry(appointment, channel):
    return DeliveryAttempt.objects.get(appointment=appointment, channel=channel)


def test_email_sent_is_logged_with_count_and_time():
    appt = make_appointment()
    record_consent(appt.patient, "email", True)
    send_reminder(appt.pk, senders={"email": OkSender(), "sms": OkSender()})
    row = entry(appt, "email")
    assert (row.outcome, row.attempt_count) == ("sent", 1)
    assert row.attempted_at is not None
    assert not DeliveryAttempt.objects.filter(channel="sms").exists()


def test_sms_consent_without_mobile_is_skipped_with_reason():
    appt = make_appointment(mobile="")
    record_consent(appt.patient, "sms", True)
    sms = OkSender()
    sms.send = lambda *a: pytest.fail("must not send")
    assert send_reminder(appt.pk, senders={"email": OkSender(), "sms": sms}) == []
    row = entry(appt, "sms")
    assert row.outcome == "skipped"
    assert row.reason == "no mobile number recorded"


@pytest.mark.parametrize(
    "kwargs, channel, reason",
    [
        ({"mobile": "abc"}, "sms", "mobile number unusable"),
        ({"email": "not-an-email"}, "email", "email address unusable"),
        ({"email": ""}, "email", "no email address recorded"),
    ],
)
def test_unusable_contact_is_skipped_with_reason(kwargs, channel, reason):
    appt = make_appointment(**kwargs)
    record_consent(appt.patient, channel, True)
    send_reminder(appt.pk, senders={"email": OkSender(), "sms": OkSender()})
    row = entry(appt, channel)
    assert (row.outcome, row.reason) == ("skipped", reason)


def test_failure_after_last_retry_is_logged_failed(settings):
    settings.REMINDER_MAX_RETRIES = 3
    appt = make_appointment()
    record_consent(appt.patient, "email", True)
    sender = DownSender()
    assert send_reminder(appt.pk, senders={"email": sender, "sms": OkSender()}) == []
    row = entry(appt, "email")
    assert (row.outcome, row.attempt_count) == ("failed", 4)
    assert "smtp down" in row.reason
    assert sender.calls == 4


def test_fail_once_then_succeed_is_sent_with_retries_counted():
    appt = make_appointment()
    record_consent(appt.patient, "email", True)
    send_reminder(appt.pk, senders={"email": FlakySender(1), "sms": OkSender()})
    row = entry(appt, "email")
    assert (row.outcome, row.attempt_count) == ("sent", 2)


def test_not_failed_while_retries_remain():
    appt = make_appointment()
    record_consent(appt.patient, "email", True)
    seen = []
    sender = DownSender(on_call=lambda: seen.append(DeliveryAttempt.objects.filter(outcome="failed").count()))
    send_reminder(appt.pk, senders={"email": sender, "sms": OkSender()})
    assert seen == [0, 0, 0, 0]
    assert DeliveryAttempt.objects.filter(outcome="failed").count() == 1


def test_both_channels_get_separate_entries():
    appt = make_appointment()
    record_consent(appt.patient, "email", True)
    record_consent(appt.patient, "sms", True)
    send_reminder(appt.pk, senders={"email": DownSender(), "sms": OkSender()})
    assert entry(appt, "email").outcome == "failed"
    assert entry(appt, "sms").outcome == "sent"
    assert DeliveryAttempt.objects.filter(appointment=appt).count() == 2


def test_staff_see_failed_delivery_on_the_appointment_record(client):
    appt = make_appointment()
    record_consent(appt.patient, "email", True)
    record_consent(appt.patient, "sms", True)
    send_reminder(appt.pk, senders={"email": DownSender(), "sms": OkSender()})
    staff = get_user_model().objects.create_superuser("staff", "s@example.com", "pw")
    client.force_login(staff)
    page = client.get(reverse("admin:bookings_appointment_change", args=[appt.pk])).content.decode()
    assert "Delivery attempts" in page
    assert "Failed" in page and "smtp down" in page and "Email" in page
    row = entry(appt, "email")
    assert row.attempted_at.strftime("%Y") in page
