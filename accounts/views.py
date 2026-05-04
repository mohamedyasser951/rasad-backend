from django.contrib.auth import get_user_model
from rest_framework import generics, status, serializers
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
import logging
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework_simplejwt.tokens import RefreshToken

logger = logging.getLogger(__name__)

from .permissions import IsAdmin
from .serializers import (
    CustomTokenObtainPairSerializer,
    UserListSerializer,
    CreateManagerSerializer,
    UpdateManagerSerializer,
    AssignCompanySerializer,
    ChangePasswordSerializer,
    ProfileSerializer,
)


class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField(help_text="The refresh token to blacklist.")

User = get_user_model()


# ─── Auth ─────────────────────────────────────────────────────────────────────

class LoginView(TokenObtainPairView):
    """POST /api/auth/login/  — returns access + refresh tokens + user info."""
    serializer_class = CustomTokenObtainPairSerializer

    def post(self, request, *args, **kwargs):
        logger.info(f"Login attempt for email: {request.data.get('email')}")
        try:
            response = super().post(request, *args, **kwargs)
            logger.info(f"Login successful for email: {request.data.get('email')}")
            return response
        except Exception as e:
            logger.error(f"Login failed for email: {request.data.get('email')} - Error: {str(e)}")
            raise e


class LogoutView(APIView):
    """POST /api/auth/logout/  — blacklists the refresh token."""
    permission_classes = [IsAuthenticated]
    serializer_class = LogoutSerializer

    def post(self, request):
        try:
            refresh_token = request.data["refresh"]
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response({"detail": "Successfully logged out."}, status=status.HTTP_200_OK)
        except Exception:
            return Response({"detail": "Invalid token."}, status=status.HTTP_400_BAD_REQUEST)


class MeView(APIView):
    """GET /api/auth/me/  — returns the current user's profile."""
    permission_classes = [IsAuthenticated]
    serializer_class = ProfileSerializer

    def get(self, request):
        serializer = ProfileSerializer(request.user)
        return Response(serializer.data)


class ChangePasswordView(APIView):
    """POST /api/auth/change-password/"""
    permission_classes = [IsAuthenticated]
    serializer_class = ChangePasswordSerializer

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = request.user
        if not user.check_password(serializer.validated_data["old_password"]):
            return Response(
                {"old_password": "Incorrect password."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user.set_password(serializer.validated_data["new_password"])
        user.save()
        return Response({"detail": "Password changed successfully."})


# ─── Admin: Manager Management ───────────────────────────────────────────────

class ManagerListCreateView(generics.ListCreateAPIView):
    """
    GET  /api/managers/       — Admin: list all managers
    POST /api/managers/       — Admin: create a new manager
    """
    permission_classes = [IsAdmin]

    def get_queryset(self):
        qs = User.objects.filter(role=User.Role.MANAGER).select_related("company")
        company_id = self.request.query_params.get("company_id")
        if company_id:
            qs = qs.filter(company_id=company_id)
        return qs

    def get_serializer_class(self):
        if self.request.method == "POST":
            return CreateManagerSerializer
        return UserListSerializer


class ManagerDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    GET    /api/managers/<id>/  — Admin: retrieve manager
    PATCH  /api/managers/<id>/  — Admin: update manager
    DELETE /api/managers/<id>/  — Admin: delete manager
    """
    permission_classes = [IsAdmin]
    queryset = User.objects.filter(role=User.Role.MANAGER).select_related("company")
    serializer_class = UpdateManagerSerializer
    http_method_names = ["get", "patch", "delete", "head", "options"]


class AssignManagerToCompanyView(generics.UpdateAPIView):
    """
    PATCH /api/managers/<id>/assign-company/  — Admin: assign manager to company
    """
    permission_classes = [IsAdmin]
    queryset = User.objects.filter(role=User.Role.MANAGER)
    serializer_class = AssignCompanySerializer
    http_method_names = ["patch", "head", "options"]
