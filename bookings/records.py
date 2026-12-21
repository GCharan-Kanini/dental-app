"""The one boundary between reminder handling and the booking records.

Reminder responses never write to an appointment directly: they go through
BookingRecords. Today the records are this system's own Appointment table
(DjangoBookingRecords); a different target can implement the same interface.
"""
from typing import Optional, Protocol

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction

from .models import Appointment, Slot


class SlotUnavailable(Exception):
    """The requested slot already holds a live appointment."""


class BookingRecords(Protocol):
    def get(self, appointment_id: int) -> Appointment:
        """Return the record, locked for update when inside a transaction."""

    def set_status(self, appointment_id: int, status: str, slot: Optional[Slot] = None) -> Appointment:
        """Write the new status (and slot, when given) to the record."""

    def create(self, patient, slot: Slot) -> Appointment:
        """Book a new appointment; raise SlotUnavailable when the slot is held."""


class DjangoBookingRecords:
    def get(self, appointment_id: int) -> Appointment:
        return Appointment.objects.select_related("patient", "slot").select_for_update().get(pk=appointment_id)

    def _slot_taken(self, slot: Slot, exclude_pk: Optional[int] = None) -> bool:
        live = Appointment.objects.filter(slot=slot).exclude(status=Appointment.Status.CANCELLED)
        if exclude_pk is not None:
            live = live.exclude(pk=exclude_pk)
        return live.exists()

    def _lock_slot(self, slot: Slot) -> None:
        # Competing claims on one slot queue up here (no-op on SQLite).
        Slot.objects.select_for_update().get(pk=slot.pk)

    def create(self, patient, slot: Slot) -> Appointment:
        try:
            with transaction.atomic():
                self._lock_slot(slot)
                if self._slot_taken(slot):
                    raise SlotUnavailable(str(slot))
                return Appointment.objects.create(patient=patient, slot=slot)
        except (IntegrityError, ValidationError) as exc:  # another write took the slot first
            raise SlotUnavailable(str(slot)) from exc

    def set_status(self, appointment_id: int, status: str, slot: Optional[Slot] = None) -> Appointment:
        appointment = self.get(appointment_id)
        appointment.status = status
        if slot is not None:
            self._lock_slot(slot)
            if self._slot_taken(slot, exclude_pk=appointment.pk):
                raise SlotUnavailable(str(slot))
            appointment.slot = slot
        try:
            # One save writes status and slot together: the appointment holds
            # the new slot or keeps the old one, never both or neither.
            with transaction.atomic():
                appointment.save()
        except (IntegrityError, ValidationError) as exc:
            if slot is None:
                raise
            raise SlotUnavailable(str(slot)) from exc  # another write took the slot first
        return appointment
