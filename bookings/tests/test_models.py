from datetime import datetime, timezone

import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction

from bookings.models import Appointment, Patient, Slot

pytestmark = pytest.mark.django_db


def make_slot(hour):
    return Slot.objects.create(starts_at=datetime(2030, 1, 1, hour, tzinfo=timezone.utc))


def test_booked_appointment_keeps_patient_slot_and_status_booked():
    patient = Patient.objects.create(name="Ada Lovelace")
    slot = make_slot(9)
    appointment = Appointment.objects.create(patient=patient, slot=slot)

    stored = Appointment.objects.get(pk=appointment.pk)
    assert stored.patient == patient
    assert stored.slot == slot
    assert stored.status == "booked"


@pytest.mark.parametrize("status", ["booked", "confirmed", "cancelled", "moved"])
def test_allowed_statuses_are_stored(status):
    appointment = Appointment.objects.create(patient=Patient.objects.create(name="A"), slot=make_slot(9), status=status)
    assert Appointment.objects.get(pk=appointment.pk).status == status


def test_other_status_is_refused_by_the_model():
    with pytest.raises(ValidationError):
        Appointment.objects.create(patient=Patient.objects.create(name="A"), slot=make_slot(9), status="pending")
    assert Appointment.objects.count() == 0


def test_other_status_is_refused_by_the_database():
    appointment = Appointment.objects.create(patient=Patient.objects.create(name="A"), slot=make_slot(9))
    with pytest.raises(IntegrityError), transaction.atomic():
        Appointment.objects.filter(pk=appointment.pk).update(status="pending")
    assert Appointment.objects.get(pk=appointment.pk).status == "booked"


def test_cancelled_appointment_releases_its_slot():
    slot = make_slot(9)
    patient = Patient.objects.create(name="A")
    Appointment.objects.create(patient=patient, slot=slot, status="cancelled")
    Appointment.objects.create(patient=patient, slot=slot)
    with pytest.raises(ValidationError):
        Appointment.objects.create(patient=patient, slot=slot)
