from django.contrib import admin
from .models import DailyWork


@admin.register(DailyWork)
class DailyWorkAdmin(admin.ModelAdmin):
    list_display = ["contractor", "supervisor_name", "activity", "workers_count", "machines_count", "status", "work_date"]
    list_filter = ["status", "work_date"]
    search_fields = ["supervisor_name", "activity", "contractor__name"]
    date_hierarchy = "work_date"
