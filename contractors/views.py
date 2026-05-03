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
    search_fields = ["name", "contact_person"]
    ordering_fields = ["name", "created_at"]

    def get_queryset(self):
        user = self.request.user
        queryset = Contractor.objects.filter(is_deleted=False).select_related("supervisor_user")
        
        # RBAC: Supervisors see only their assigned contractors, Admins see everything
        if user.is_authenticated and user.role == "supervisor":
            queryset = queryset.filter(supervisor_user=user)

        return (
            queryset
            .annotate(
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

    @extend_schema(summary="قائمة المقاولين غير المرتبطين بمشرف")
    @action(detail=False, methods=["get"])
    def unassigned(self, request):
        # We use supervisor_user__isnull=True because the OneToOne is on User
        unassigned = Contractor.objects.filter(
            is_deleted=False, 
            supervisor_user__isnull=True
        ).order_by("name")
        serializer = self.get_serializer(unassigned, many=True)
        return Response(serializer.data)
