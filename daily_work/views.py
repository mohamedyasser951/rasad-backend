from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from drf_spectacular.utils import extend_schema, extend_schema_view

from common.permissions import IsUser, IsManagerOrReadOnly
from common.utils import SoftDeleteMixin
from .models import DailyWork
from .serializers import DailyWorkSerializer
from .filters import DailyWorkFilter


@extend_schema(tags=["Daily Work"])
@extend_schema_view(
    list=extend_schema(summary="قائمة الأعمال اليومية"),
    create=extend_schema(summary="إضافة عمل يومي"),
    retrieve=extend_schema(summary="تفاصيل عمل يومي"),
    update=extend_schema(summary="تعديل عمل يومي"),
    partial_update=extend_schema(summary="تعديل جزئي"),
    destroy=extend_schema(summary="حذف عمل يومي"),
)
class DailyWorkViewSet(SoftDeleteMixin, viewsets.ModelViewSet):
    serializer_class = DailyWorkSerializer
    permission_classes = [IsUser]
    filterset_class = DailyWorkFilter
    search_fields = ["supervisor_name", "activity", "notes", "contractor__name", "location_name"]
    ordering_fields = ["created_at", "work_date", "status"]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get_queryset(self):
        return DailyWork.objects.filter(is_deleted=False).select_related("contractor", "created_by")

    def get_permissions(self):
        if self.action in ["update", "partial_update", "destroy"]:
            return [IsManagerOrReadOnly()]
        return [IsUser()]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @extend_schema(summary="تغيير حالة العمل اليومي")
    @action(detail=True, methods=["patch"])
    def change_status(self, request, pk=None):
        entry = self.get_object()
        new_status = request.data.get("status")
        valid = [c[0] for c in DailyWork.STATUS_CHOICES]
        if new_status not in valid:
            return Response({"detail": f"حالة غير صالحة. الخيارات: {valid}"}, status=400)
        entry.status = new_status
        entry.save(update_fields=["status", "updated_at"])
        return Response(DailyWorkSerializer(entry, context={"request": request}).data)
