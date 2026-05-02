from django.contrib import admin
from .models import Report


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ["report_number", "type", "status", "location_name", "observer_name", "contractor", "created_at"]
    list_filter = ["type", "status"]
    search_fields = ["report_number", "location_name", "observer_name"]
    date_hierarchy = "created_at"
