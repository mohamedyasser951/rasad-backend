from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    LoginView,
    LogoutView,
    MeView,
    ChangePasswordView,
    ManagerListCreateView,
    ManagerDetailView,
    AssignManagerToCompanyView,
)

urlpatterns = [
    # Auth
    path("login/", LoginView.as_view(), name="auth-login"),
    path("logout/", LogoutView.as_view(), name="auth-logout"),
    path("refresh/", TokenRefreshView.as_view(), name="auth-refresh"),
    path("me/", MeView.as_view(), name="auth-me"),
    path("change-password/", ChangePasswordView.as_view(), name="auth-change-password"),

    # Admin: Manager management
    path("managers/", ManagerListCreateView.as_view(), name="manager-list-create"),
    path("managers/<int:pk>/", ManagerDetailView.as_view(), name="manager-detail"),
    path("managers/<int:pk>/assign-company/", AssignManagerToCompanyView.as_view(),
         name="manager-assign-company"),
]
