from rest_framework import serializers

class DashboardKpiSerializer(serializers.Serializer):
    total_reports = serializers.IntegerField()
    daily_reports = serializers.IntegerField()
    active_contractors = serializers.IntegerField()
    pending_daily_work = serializers.IntegerField()

class StatusBreakdownSerializer(serializers.Serializer):
    status = serializers.CharField()
    count = serializers.IntegerField()

class TypeBreakdownSerializer(serializers.Serializer):
    type = serializers.CharField()
    count = serializers.IntegerField()

class MapPointSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    report_number = serializers.CharField()
    location_name = serializers.CharField()
    latitude = serializers.FloatField()
    longitude = serializers.FloatField()
    status = serializers.CharField()
    type = serializers.CharField()

class DashboardResponseDataSerializer(serializers.Serializer):
    kpis = DashboardKpiSerializer()
    status_breakdown = StatusBreakdownSerializer(many=True)
    type_breakdown = TypeBreakdownSerializer(many=True)
    map_points = MapPointSerializer(many=True)

class DashboardSerializer(serializers.Serializer):
    status = serializers.CharField()
    data = DashboardResponseDataSerializer()
