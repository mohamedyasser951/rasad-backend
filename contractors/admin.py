from django.contrib import admin
from .models import Contractor


@admin.register(Contractor)
class ContractorAdmin(admin.ModelAdmin):
    list_display = ["name", "supervisor_user", "is_active", "phone", "created_at"]
    list_filter = ["is_active"]
    search_fields = ["name", "contact_person"]
