import pytest
from django.db import connection
from django.db.migrations.executor import MigrationExecutor

pytestmark = pytest.mark.django_db(transaction=True)


def test_appointments_stored_before_reminders_keep_patient_slot_and_status():
    executor = MigrationExecutor(connection)
    executor.migrate([("bookings", "0001_initial")])
    old_apps = executor.loader.project_state([("bookings", "0001_initial")]).apps

    patient = old_apps.get_model("bookings", "Patient").objects.create(name="Old Patient")
    slot = old_apps.get_model("bookings", "Slot").objects.create(starts_at="2020-05-05T10:00:00Z")
    old = old_apps.get_model("bookings", "Appointment").objects.create(patient=patient, slot=slot)

    executor = MigrationExecutor(connection)
    executor.migrate([("bookings", "0002_appointment_status")])
    new_apps = executor.loader.project_state([("bookings", "0002_appointment_status")]).apps

    migrated = new_apps.get_model("bookings", "Appointment").objects.get(pk=old.pk)
    assert migrated.patient_id == patient.pk
    assert migrated.slot_id == slot.pk
    assert migrated.status == "booked"
