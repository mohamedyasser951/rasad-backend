from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from drf_spectacular.utils import extend_schema, extend_schema_view

from common.permissions import IsUser, IsManagerOrReadOnly
from common.utils import SoftDeleteMixin
from .models import Report
from .serializers import ReportSerializer
from .filters import ReportFilter


@extend_schema(tags=["Reports"])
@extend_schema_view(
    list=extend_schema(summary="قائمة البلاغات"),
    create=extend_schema(summary="إضافة بلاغ جديد"),
    retrieve=extend_schema(summary="تفاصيل البلاغ"),
    update=extend_schema(summary="تعديل بلاغ"),
    partial_update=extend_schema(summary="تعديل جزئي"),
    destroy=extend_schema(summary="حذف بلاغ"),
)
class ReportViewSet(SoftDeleteMixin, viewsets.ModelViewSet):
    serializer_class = ReportSerializer
    permission_classes = [IsUser]
    filterset_class = ReportFilter
    search_fields = ["report_number", "location_name", "observer_name", "notes", "contractor__name"]
    ordering_fields = ["created_at", "report_number", "status", "type"]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_queryset(self):
        return Report.objects.filter(is_deleted=False).select_related("contractor", "created_by")

    def get_permissions(self):
        if self.action in ["update", "partial_update", "destroy"]:
            return [IsManagerOrReadOnly()]
        return [IsUser()]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @extend_schema(summary="تغيير حالة البلاغ")
    @action(detail=True, methods=["patch"])
    def change_status(self, request, pk=None):
        report = self.get_object()
        new_status = request.data.get("status")
        valid = [c[0] for c in Report.STATUS_CHOICES]
        if new_status not in valid:
            return Response({"detail": f"حالة غير صالحة. الخيارات: {valid}"}, status=400)
        report.status = new_status
        report.save(update_fields=["status", "updated_at"])
        return Response(ReportSerializer(report, context={"request": request}).data)
