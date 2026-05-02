"""
Auth ViewSet: login, register, refresh, logout, me.
"""
from django.contrib.auth import get_user_model
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView
from rest_framework_simplejwt.exceptions import TokenError
from drf_spectacular.utils import extend_schema, extend_schema_view

from .serializers import (
    RegisterSerializer,
    UserProfileSerializer,
    CustomTokenObtainPairSerializer,
)

User = get_user_model()


@extend_schema(tags=["Auth"])
class AuthViewSet(viewsets.ViewSet):
    permission_classes = [AllowAny]

    @extend_schema(
        request={"application/json": {"type": "object", "properties": {
            "email": {"type": "string"}, "password": {"type": "string"}
        }}},
        responses={200: UserProfileSerializer},
        summary="تسجيل الدخول / Login",
    )
    def login(self, request):
        serializer = CustomTokenObtainPairSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(
            {"status": "success", **serializer.validated_data},
            status=status.HTTP_200_OK,
        )

    @extend_schema(
        request=RegisterSerializer,
        responses={201: UserProfileSerializer},
        summary="إنشاء حساب / Register",
    )
    def register(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response(
            {
                "status": "success",
                "message": "تم إنشاء الحساب بنجاح.",
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "user": UserProfileSerializer(user).data,
            },
            status=status.HTTP_201_CREATED,
        )

    @extend_schema(
        request={"application/json": {"type": "object", "properties": {"refresh": {"type": "string"}}}},
        summary="تجديد التوكن / Refresh Token",
    )
    def refresh(self, request):
        serializer = TokenRefreshView.get_serializer_class()(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response({"status": "success", **serializer.validated_data})

    @extend_schema(
        request={"application/json": {"type": "object", "properties": {"refresh": {"type": "string"}}}},
        summary="تسجيل الخروج / Logout",
    )
    def logout(self, request):
        try:
            refresh_token = request.data.get("refresh")
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
            return Response({"status": "success", "message": "تم تسجيل الخروج."}, status=status.HTTP_200_OK)
        except TokenError:
            return Response({"status": "error", "detail": "توكن غير صالح."}, status=status.HTTP_400_BAD_REQUEST)

    @extend_schema(responses={200: UserProfileSerializer}, summary="بيانات المستخدم الحالي / Me")
    def me(self, request):
        if not request.user.is_authenticated:
            return Response({"detail": "غير مصرح."}, status=status.HTTP_401_UNAUTHORIZED)
        serializer = UserProfileSerializer(request.user)
        return Response({"status": "success", "data": serializer.data})
