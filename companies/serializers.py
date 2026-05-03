from django.contrib.auth import get_user_model
from rest_framework import serializers
from .models import Company

User = get_user_model()


class CompanySerializer(serializers.ModelSerializer):
    manager_count = serializers.SerializerMethodField()

    class Meta:
        model = Company
        fields = ["id", "name", "description", "is_active", "manager_count", "created_at", "updated_at"]
        read_only_fields = ["id", "created_at", "updated_at"]

    def get_manager_count(self, obj):
        return obj.managers.filter(is_active=True).count()


class CompanyDetailSerializer(CompanySerializer):
    """Detailed company view including manager list."""
    managers = serializers.SerializerMethodField()

    class Meta(CompanySerializer.Meta):
        fields = CompanySerializer.Meta.fields + ["managers"]

    def get_managers(self, obj):
        from accounts.serializers import UserListSerializer
        return UserListSerializer(
            obj.managers.filter(is_active=True), many=True
        ).data
