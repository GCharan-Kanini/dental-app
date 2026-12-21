from datetime import datetime, timezone

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

from bookings.models import Appointment, Patient, Slot
from bookings.records import DjangoBookingRecords, SlotUnavailable
from bookings.services import ReminderResponseError, apply_reminder_response

pytestmark = pytest.mark.django_db


def make_slot(hour):
    return Slot.objects.create(starts_at=datetime(2030, 1, 1, hour, tzinfo=timezone.utc))


@pytest.fixture
def appointment():
    return Appointment.objects.create(patient=Patient.objects.create(name="Grace Hopper"), slot=make_slot(9))


def read_from_records(appointment_id):
    return DjangoBookingRecords().get(appointment_id)


def test_confirm_sets_confirmed_in_the_records(appointment):
    apply_reminder_response(appointment.pk, "confirm")
    assert read_from_records(appointment.pk).status == "confirmed"


def test_cancel_sets_cancelled_in_the_records(appointment):
    apply_reminder_response(appointment.pk, "cancel")
    assert read_from_records(appointment.pk).status == "cancelled"


def test_move_sets_moved_and_updates_the_same_record_slot(appointment):
    old_slot = appointment.slot
    new_slot = make_slot(11)
    apply_reminder_response(appointment.pk, "move", new_slot=new_slot)

    stored = read_from_records(appointment.pk)
    assert stored.status == "moved"
    assert stored.slot == new_slot
    assert Appointment.objects.count() == 1  # same row, no history
    # the old slot is free again
    Appointment.objects.create(patient=stored.patient, slot=old_slot)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"action": "reschedule"},
        {"action": "move"},  # no new slot
        {"action": "confirm", "new_slot": "x"},
    ],
)
def test_invalid_responses_leave_the_record_unchanged(appointment, kwargs):
    if kwargs.get("new_slot") == "x":
        kwargs = {**kwargs, "new_slot": make_slot(12)}
    with pytest.raises(ReminderResponseError):
        apply_reminder_response(appointment.pk, **kwargs)
    stored = read_from_records(appointment.pk)
    assert (stored.status, stored.slot) == ("booked", appointment.slot)


def test_only_booked_appointments_can_be_answered(appointment):
    apply_reminder_response(appointment.pk, "cancel")
    with pytest.raises(ReminderResponseError):
        apply_reminder_response(appointment.pk, "confirm")
    assert read_from_records(appointment.pk).status == "cancelled"


def test_move_to_a_taken_slot_is_refused_and_changes_nothing(appointment):
    taken = make_slot(10)
    Appointment.objects.create(patient=appointment.patient, slot=taken)
    with pytest.raises(SlotUnavailable):
        apply_reminder_response(appointment.pk, "move", new_slot=taken)
    stored = read_from_records(appointment.pk)
    assert (stored.status, stored.slot) == ("booked", appointment.slot)


def test_every_change_goes_through_the_booking_records_boundary(appointment):
    calls = []

    class SpyRecords(DjangoBookingRecords):
        def set_status(self, appointment_id, status, slot=None):
            calls.append((appointment_id, status))
            return super().set_status(appointment_id, status, slot)

    apply_reminder_response(appointment.pk, "confirm", records=SpyRecords())
    assert calls == [(appointment.pk, "confirmed")]


def test_staff_see_patient_slot_and_changed_status_in_the_booking_records(client, appointment):
    get_user_model().objects.create_superuser("staff", "staff@example.com", "pw-for-tests-123")
    client.login(username="staff", password="pw-for-tests-123")
    url = reverse("admin:bookings_appointment_changelist")

    page = client.get(url).content.decode()
    assert "Grace Hopper" in page and "2030-01-01 09:00" in page and "Booked" in page

    apply_reminder_response(appointment.pk, "confirm")
    assert "Confirmed" in client.get(url).content.decode()

    change = client.get(reverse("admin:bookings_appointment_change", args=[appointment.pk])).content.decode()
    assert "Grace Hopper" in change and "2030-01-01 09:00" in change and "confirmed" in change
