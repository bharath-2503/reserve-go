from django.contrib import admin
from .models import Service, Booking

admin.site.site_header = "Reserve go administration"
admin.site.site_title = "Reserve go"
admin.site.index_title = "Services and reservations"


@admin.register(Service)
class Services(admin.ModelAdmin):
    list_display = ("name", "kind", "area", "price", "capacity", "active")
    list_filter = ("kind", "active")
    search_fields = ("name", "area")

    def get_readonly_fields(self, request, obj=None):
        return ("kind",) if obj and obj.booking_set.exists() else ()


@admin.register(Booking)
class Reservations(admin.ModelAdmin):
    list_display = (
        "id",
        "service",
        "customer",
        "start",
        "end",
        "guests",
        "total",
        "status",
    )
    list_filter = ("status", "service__kind", "start")
    search_fields = ("customer__username", "service__name")
    readonly_fields = [f.name for f in Booking._meta.fields]
    actions = ["confirm", "cancel"]

    def has_add_permission(self, request):
        return False

    @admin.action(description="Confirm pending bookings", permissions=["change"])
    def confirm(self, request, queryset):
        count = queryset.filter(status="pending").update(status="confirmed")
        self.message_user(request, f"{count} confirmed")

    @admin.action(description="Cancel selected bookings", permissions=["change"])
    def cancel(self, request, queryset):
        count = queryset.exclude(status="cancelled").update(status="cancelled")
        self.message_user(request, f"{count} cancelled")
