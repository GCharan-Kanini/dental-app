"""The one boundary between reminder handling and the booking records.

Reminder responses never write to an appointment directly: they go through
BookingRecords. Today the records are this system's own Appointment table
(DjangoBookingRecords); a different target can implement the same interface.
"""
from typing import Optional, Protocol

from django.db import IntegrityError, transaction

from .models import Appointment, Slot


class SlotUnavailable(Exception):
    """The requested slot already holds a live appointment."""


class BookingRecords(Protocol):
    def get(self, appointment_id: int) -> Appointment:
        """Return the record, locked for update when inside a transaction."""

    def set_status(self, appointment_id: int, status: str, slot: Optional[Slot] = None) -> Appointment:
        """Write the new status (and slot, when given) to the record."""


class DjangoBookingRecords:
    def get(self, appointment_id: int) -> Appointment:
        return Appointment.objects.select_related("patient", "slot").select_for_update().get(pk=appointment_id)

    def set_status(self, appointment_id: int, status: str, slot: Optional[Slot] = None) -> Appointment:
        appointment = self.get(appointment_id)
        appointment.status = status
        if slot is not None:
            taken = (
                Appointment.objects.filter(slot=slot)
                .exclude(pk=appointment.pk)
                .exclude(status=Appointment.Status.CANCELLED)
                .exists()
            )
            if taken:
                raise SlotUnavailable(str(slot))
            appointment.slot = slot
        try:
            with transaction.atomic():
                appointment.save()
        except IntegrityError as exc:  # another write took the slot first
            raise SlotUnavailable(str(slot)) from exc
        return appointment
