from datetime import datetime, timezone

import pytest

from bookings.models import Appointment, Patient, Slot
from bookings.records import DjangoBookingRecords, SlotUnavailable
from bookings.services import ReminderResponseError, apply_reminder_response, book_appointment

pytestmark = pytest.mark.django_db


def make_slot(hour):
    return Slot.objects.create(starts_at=datetime(2030, 1, 1, hour, tzinfo=timezone.utc))


def make_patient(name="P"):
    return Patient.objects.create(name=name)


def stored(appointment):
    return Appointment.objects.get(pk=appointment.pk)


def live_holders(slot):
    return list(Appointment.objects.filter(slot=slot).exclude(status="cancelled"))


def test_second_booking_into_a_held_slot_is_refused():
    slot = make_slot(9)
    first = book_appointment(make_patient("A"), slot)
    with pytest.raises(SlotUnavailable):
        book_appointment(make_patient("B"), slot)
    assert live_holders(slot) == [first]
    assert Appointment.objects.count() == 1


def test_cancel_releases_the_slot_for_another_booking():
    slot = make_slot(9)
    first = book_appointment(make_patient("A"), slot)
    apply_reminder_response(first.pk, "cancel")
    assert stored(first).status == "cancelled"
    second = book_appointment(make_patient("B"), slot)
    assert live_holders(slot) == [second]


def test_reschedule_to_a_free_slot_moves_and_releases_the_original():
    old, new = make_slot(9), make_slot(10)
    appointment = book_appointment(make_patient("A"), old)
    apply_reminder_response(appointment.pk, "move", new_slot=new)
    assert (stored(appointment).slot, stored(appointment).status) == (new, "moved")
    other = book_appointment(make_patient("B"), old)
    assert live_holders(old) == [other]


def test_reschedule_to_a_held_slot_is_refused_and_changes_nothing():
    old, held = make_slot(9), make_slot(10)
    appointment = book_appointment(make_patient("A"), old)
    other = book_appointment(make_patient("B"), held)
    with pytest.raises(SlotUnavailable):
        apply_reminder_response(appointment.pk, "move", new_slot=held)
    assert (stored(appointment).slot, stored(appointment).status) == (old, "booked")
    assert live_holders(held) == [other]


def test_reschedule_into_a_slot_released_by_a_cancellation_succeeds():
    old, freed = make_slot(9), make_slot(10)
    appointment = book_appointment(make_patient("A"), old)
    other = book_appointment(make_patient("B"), freed)
    apply_reminder_response(other.pk, "cancel")
    apply_reminder_response(appointment.pk, "move", new_slot=freed)
    assert (stored(appointment).slot, stored(appointment).status) == (freed, "moved")


@pytest.mark.parametrize("rule", ["same_slot", "not_booked", "no_slot"])
def test_broken_booking_rule_leaves_the_appointment_unchanged(rule):
    old, new = make_slot(9), make_slot(10)
    appointment = book_appointment(make_patient("A"), old)
    if rule == "not_booked":
        apply_reminder_response(appointment.pk, "confirm")
    expected = (old, stored(appointment).status)
    new_slot = {"same_slot": old, "not_booked": new, "no_slot": None}[rule]
    with pytest.raises(ReminderResponseError):
        apply_reminder_response(appointment.pk, "move", new_slot=new_slot)
    assert (stored(appointment).slot, stored(appointment).status) == expected


class BlindRecords(DjangoBookingRecords):
    """Simulates a competitor claiming the slot after the availability check."""

    def _slot_taken(self, slot, exclude_pk=None):
        return False


def test_losing_a_race_for_a_slot_leaves_the_move_unchanged():
    old, contested = make_slot(9), make_slot(10)
    appointment = book_appointment(make_patient("A"), old)
    winner = book_appointment(make_patient("B"), contested)
    with pytest.raises(SlotUnavailable):
        apply_reminder_response(appointment.pk, "move", new_slot=contested, records=BlindRecords())
    assert (stored(appointment).slot, stored(appointment).status) == (old, "booked")
    assert live_holders(contested) == [winner]
    assert live_holders(old) == [stored(appointment)]


def test_losing_a_race_for_a_slot_leaves_the_booking_refused():
    slot = make_slot(9)
    winner = book_appointment(make_patient("A"), slot)
    with pytest.raises(SlotUnavailable):
        book_appointment(make_patient("B"), slot, records=BlindRecords())
    assert live_holders(slot) == [winner]
