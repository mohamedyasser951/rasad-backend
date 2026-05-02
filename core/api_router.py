"""
Central API router – mounts all app routers under /api/v1/
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from accounts.views import AuthViewSet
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
    path("auth/login/", AuthViewSet.as_view({"post": "login"}), name="auth-login"),
    path("auth/register/", AuthViewSet.as_view({"post": "register"}), name="auth-register"),
    path("auth/refresh/", AuthViewSet.as_view({"post": "refresh"}), name="auth-refresh"),
    path("auth/logout/", AuthViewSet.as_view({"post": "logout"}), name="auth-logout"),
    path("auth/me/", AuthViewSet.as_view({"get": "me"}), name="auth-me"),

    # Dashboard
    path("dashboard/", DashboardView.as_view(), name="dashboard"),

    # Resource routes
    path("", include(router.urls)),
]
