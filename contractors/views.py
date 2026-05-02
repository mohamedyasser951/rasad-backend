from django.db.models import Count, Q
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, extend_schema_view

from common.permissions import IsManagerOrReadOnly
from common.utils import SoftDeleteMixin
from .models import Contractor
from .serializers import ContractorSerializer
from .filters import ContractorFilter


@extend_schema(tags=["Contractors"])
@extend_schema_view(
    list=extend_schema(summary="قائمة المقاولين"),
    create=extend_schema(summary="إضافة مقاول"),
    retrieve=extend_schema(summary="تفاصيل مقاول"),
    update=extend_schema(summary="تعديل مقاول"),
    partial_update=extend_schema(summary="تعديل جزئي"),
    destroy=extend_schema(summary="حذف مقاول"),
)
class ContractorViewSet(SoftDeleteMixin, viewsets.ModelViewSet):
    serializer_class = ContractorSerializer
    permission_classes = [IsManagerOrReadOnly]
    filterset_class = ContractorFilter
    search_fields = ["name", "commercial_register", "contact_person"]
    ordering_fields = ["name", "classification", "created_at"]

    def get_queryset(self):
        return (
            Contractor.objects.filter(is_deleted=False)
            .annotate(
                violations_count=Count("reports", filter=Q(reports__status="violation"), distinct=True),
                reports_count=Count("reports", distinct=True),
                daily_work_count=Count("dailywork", distinct=True),
            )
            .order_by("name")
        )

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @extend_schema(summary="ملف المقاول (التقارير + الأعمال اليومية)")
    @action(detail=True, methods=["get"])
    def profile(self, request, pk=None):
        from reports.serializers import ReportSerializer
        from daily_work.serializers import DailyWorkSerializer
        contractor = self.get_object()
        reports = contractor.reports.filter(is_deleted=False).order_by("-created_at")[:10]
        daily = contractor.dailywork.filter(is_deleted=False).order_by("-created_at")[:10]
        return Response({
            "contractor": ContractorSerializer(contractor).data,
            "recent_reports": ReportSerializer(reports, many=True, context={"request": request}).data,
            "recent_daily_work": DailyWorkSerializer(daily, many=True, context={"request": request}).data,
        })
