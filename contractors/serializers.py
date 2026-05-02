from rest_framework import serializers
from .models import Contractor


class ContractorMinimalSerializer(serializers.ModelSerializer):
    """Used as nested object inside Report / DailyWork."""
    class Meta:
        model = Contractor
        fields = ["id", "name", "classification"]


class ContractorSerializer(serializers.ModelSerializer):
    classification_display = serializers.CharField(source="get_classification_display", read_only=True)
    # Aggregated from related objects – populated by the viewset queryset
    reports_count = serializers.IntegerField(read_only=True, default=0)
    daily_work_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Contractor
        fields = [
            "id", "name", "classification", "classification_display",
            "commercial_register", "contact_person", "phone", "email",
            "is_active", "reports_count", "daily_work_count",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

