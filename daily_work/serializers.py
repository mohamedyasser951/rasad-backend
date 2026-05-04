from rest_framework import serializers
from drf_spectacular.utils import extend_schema_field
from contractors.models import Contractor
from contractors.serializers import ContractorMinimalSerializer
from .models import DailyWork


class DailyWorkSerializer(serializers.ModelSerializer):
    contractor = ContractorMinimalSerializer(read_only=True)
    contractor_id = serializers.PrimaryKeyRelatedField(
        source="contractor",
        queryset=Contractor.objects.all(),
        write_only=True,
    )
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    before_image_url = serializers.SerializerMethodField()
    after_image_url = serializers.SerializerMethodField()

    class Meta:
        model = DailyWork
        fields = [
            "id", "contractor", "contractor_id",
            "supervisor_name", "activity", "workers_count", "machines_count",
            "latitude", "longitude", "location_name",
            "notes", "status", "status_display",
            "before_image", "before_image_url", "after_image", "after_image_url",
            "work_date", "created_at", "updated_at", "created_by",
        ]
        read_only_fields = ["id", "work_date", "created_at", "updated_at", "created_by"]

    @extend_schema_field(serializers.URLField())
    def get_before_image_url(self, obj):
        req = self.context.get("request")
        return req.build_absolute_uri(obj.before_image.url) if obj.before_image and req else None

    @extend_schema_field(serializers.URLField())
    def get_after_image_url(self, obj):
        req = self.context.get("request")
        return req.build_absolute_uri(obj.after_image.url) if obj.after_image and req else None
