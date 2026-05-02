from django.contrib import admin
from .models import Contractor


@admin.register(Contractor)
class ContractorAdmin(admin.ModelAdmin):
    list_display = ["name", "classification", "is_active", "phone", "created_at"]
    list_filter = ["classification", "is_active"]
    search_fields = ["name", "commercial_register"]
