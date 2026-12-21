from typing import Optional

from django.db import transaction

from .models import Appointment, Slot
from .records import BookingRecords, DjangoBookingRecords, SlotUnavailable  # noqa: F401
from .reminders import send_reminder  # noqa: F401

CONFIRM = "confirm"
CANCEL = "cancel"
MOVE = "move"

_STATUS_FOR_ACTION = {
    CONFIRM: Appointment.Status.CONFIRMED,
    CANCEL: Appointment.Status.CANCELLED,
    MOVE: Appointment.Status.MOVED,
}


class ReminderResponseError(Exception):
    """The reminder response cannot be applied; the record is left unchanged."""


def book_appointment(patient, slot: Slot, records: Optional[BookingRecords] = None) -> Appointment:
    """Book a patient into a slot; refused with SlotUnavailable when the slot is held."""
    records = records or DjangoBookingRecords()
    with transaction.atomic():
        return records.create(patient, slot)


def apply_reminder_response(
    appointment_id: int,
    action: str,
    new_slot: Optional[Slot] = None,
    records: Optional[BookingRecords] = None,
) -> Appointment:
    """Turn a patient's reminder response into a status change in the booking records.

    confirm -> confirmed, cancel -> cancelled, move -> moved (the same record
    takes the new slot; no history is kept). Only a booked appointment can
    be answered.
    """
    if action not in _STATUS_FOR_ACTION:
        raise ReminderResponseError(f"Unknown reminder response: {action!r}")
    if action == MOVE and new_slot is None:
        raise ReminderResponseError("A move needs the new time slot")
    if action != MOVE and new_slot is not None:
        raise ReminderResponseError("Only a move takes a new time slot")

    records = records or DjangoBookingRecords()
    with transaction.atomic():
        current = records.get(appointment_id)
        if current.status != Appointment.Status.BOOKED:
            raise ReminderResponseError(
                f"Appointment {appointment_id} is {current.status}, only a booked appointment can be answered"
            )
        if action == MOVE and new_slot == current.slot:
            raise ReminderResponseError("The new time slot is the current one")
        return records.set_status(appointment_id, _STATUS_FOR_ACTION[action], slot=new_slot)
