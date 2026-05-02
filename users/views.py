from django.contrib.auth import get_user_model
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, extend_schema_view

from common.permissions import IsAdmin
from .serializers import UserListSerializer, UserCreateSerializer, UserUpdateSerializer

User = get_user_model()


@extend_schema(tags=["Users"])
@extend_schema_view(
    list=extend_schema(summary="قائمة المستخدمين"),
    create=extend_schema(summary="إضافة مستخدم"),
    retrieve=extend_schema(summary="تفاصيل مستخدم"),
    update=extend_schema(summary="تعديل مستخدم"),
    partial_update=extend_schema(summary="تعديل جزئي"),
    destroy=extend_schema(summary="حذف مستخدم"),
)
class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all().order_by("-date_joined")
    permission_classes = [IsAdmin]
    filterset_fields = ["role", "is_active"]
    search_fields = ["email", "username", "full_name"]
    ordering_fields = ["date_joined", "email"]

    def get_serializer_class(self):
        if self.action == "create":
            return UserCreateSerializer
        if self.action in ["update", "partial_update"]:
            return UserUpdateSerializer
        return UserListSerializer

    @extend_schema(summary="تغيير كلمة المرور")
    @action(detail=True, methods=["post"])
    def set_password(self, request, pk=None):
        user = self.get_object()
        password = request.data.get("password")
        if not password or len(password) < 8:
            return Response({"detail": "كلمة المرور يجب أن تكون 8 أحرف على الأقل."}, status=400)
        user.set_password(password)
        user.save()
        return Response({"status": "success", "message": "تم تغيير كلمة المرور."})
