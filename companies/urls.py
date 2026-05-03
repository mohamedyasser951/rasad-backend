from django.urls import path
from .views import CompanyListCreateView, CompanyDetailView, CompanyDashboardView

urlpatterns = [
    path("companies/", CompanyListCreateView.as_view(), name="company-list-create"),
    path("companies/<int:pk>/", CompanyDetailView.as_view(), name="company-detail"),
    path("companies/<int:company_id>/dashboard/", CompanyDashboardView.as_view(),
         name="company-dashboard"),
]
