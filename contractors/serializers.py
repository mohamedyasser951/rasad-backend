from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Contractor

User = get_user_model()


class UserMinimalSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "name", "email"]


class ContractorMinimalSerializer(serializers.ModelSerializer):
    """Used as nested object inside Report / DailyWork."""
    class Meta:
        model = Contractor
        fields = ["id", "name"]


class ContractorSerializer(serializers.ModelSerializer):
    supervisor = UserMinimalSerializer(source="supervisor_user", read_only=True)
    
    # Aggregated from related objects – populated by the viewset queryset
    reports_count = serializers.IntegerField(read_only=True, default=0)
    daily_work_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Contractor
        fields = [
            "id", "name", "supervisor",
            "contact_person", "phone", "email",
            "is_active", "reports_count", "daily_work_count",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


