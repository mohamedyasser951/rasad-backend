"""
Central API router – mounts all app routers under /api/v1/
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from accounts.views import LoginView, LogoutView, MeView, ChangePasswordView
from users.views import UserViewSet
from contractors.views import ContractorViewSet
from reports.views import ReportViewSet
from daily_work.views import DailyWorkViewSet
from dashboard.views import DashboardView

router = DefaultRouter()
router.register(r"users", UserViewSet, basename="users")
router.register(r"contractors", ContractorViewSet, basename="contractors")
router.register(r"reports", ReportViewSet, basename="reports")
router.register(r"daily-work", DailyWorkViewSet, basename="daily-work")

urlpatterns = [
    # Auth endpoints
    path("auth/login/", LoginView.as_view(), name="auth-login"),
    path("auth/logout/", LogoutView.as_view(), name="auth-logout"),
    path("auth/me/", MeView.as_view(), name="auth-me"),
    path("auth/change-password/", ChangePasswordView.as_view(), name="auth-change-password"),

    # Dashboard
    path("dashboard/", DashboardView.as_view(), name="dashboard"),

    # Resource routes
    path("", include(router.urls)),
]
