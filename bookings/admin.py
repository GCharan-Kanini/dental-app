from django.contrib import admin

from .models import Appointment, ConsentRecord, DeliveryAttempt, Patient, Slot


class ReadOnlyAdminMixin:
    def has_add_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


class DeliveryAttemptInline(ReadOnlyAdminMixin, admin.TabularInline):
    """Each reminder channel's logged outcome, so staff see failed deliveries."""

    model = DeliveryAttempt
    fields = ("channel", "outcome", "reason", "attempt_count", "attempted_at")
    readonly_fields = fields
    extra = 0


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    """The booking records staff use: patient, time slot and current status."""

    list_display = ("patient", "slot", "status")
    list_filter = ("status",)
    list_select_related = ("patient", "slot")
    inlines = [DeliveryAttemptInline]


@admin.register(ConsentRecord)
class ConsentRecordAdmin(admin.ModelAdmin):
    list_display = ("patient", "channel", "given", "recorded_at")
    list_filter = ("channel", "given")


@admin.register(DeliveryAttempt)
class DeliveryAttemptAdmin(ReadOnlyAdminMixin, admin.ModelAdmin):
    list_display = ("appointment", "channel", "outcome", "reason", "attempt_count", "attempted_at")
    list_filter = ("outcome", "channel")
    list_select_related = ("appointment__patient", "appointment__slot")


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "mobile")


admin.site.register(Slot)
