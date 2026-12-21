from django.contrib import admin

from .models import Appointment, ConsentRecord, Patient, Slot


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    """The booking records staff use: patient, time slot and current status."""

    list_display = ("patient", "slot", "status")
    list_filter = ("status",)
    list_select_related = ("patient", "slot")


@admin.register(ConsentRecord)
class ConsentRecordAdmin(admin.ModelAdmin):
    list_display = ("patient", "channel", "given", "recorded_at")
    list_filter = ("channel", "given")


admin.site.register(Patient)
admin.site.register(Slot)
