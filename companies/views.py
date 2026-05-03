from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated

from accounts.permissions import IsAdmin, IsAdminOrManager
from .mixins import CompanyFilterMixin
from .models import Company
from .serializers import CompanySerializer, CompanyDetailSerializer


class CompanyListCreateView(generics.ListCreateAPIView):
    """
    GET  /api/companies/      — Admin: all companies | Manager: own company only
    POST /api/companies/      — Admin only: create company
    """
    queryset = Company.objects.all()

    def get_permissions(self):
        if self.request.method == "POST":
            return [IsAdmin()]
        return [IsAdminOrManager()]

    def get_serializer_class(self):
        if self.request.method == "GET":
            return CompanyDetailSerializer
        return CompanySerializer

    def get_queryset(self):
        user = self.request.user
        qs = Company.objects.all()

        if user.is_manager:
            # Manager: can only see their own company
            if not user.company_id:
                return qs.none()
            return qs.filter(id=user.company_id)

        # Admin: optional filters
        is_active = self.request.query_params.get("is_active")
        if is_active is not None:
            qs = qs.filter(is_active=is_active.lower() == "true")
        return qs


class CompanyDetailView(CompanyFilterMixin, generics.RetrieveUpdateDestroyAPIView):
    """
    GET    /api/companies/<id>/   — Admin or Manager (own company only)
    PATCH  /api/companies/<id>/   — Admin only
    DELETE /api/companies/<id>/   — Admin only
    """
    queryset = Company.objects.all()
    serializer_class = CompanyDetailSerializer
    http_method_names = ["get", "patch", "delete", "head", "options"]

    def get_permissions(self):
        if self.request.method in ("PATCH", "DELETE"):
            return [IsAdmin()]
        return [IsAdminOrManager()]

    def get_company_id_from_url(self):
        return self.kwargs.get("pk")

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        # Soft delete instead of hard delete to preserve data integrity
        instance.is_active = False
        instance.save()
        return Response(
            {"detail": f"Company '{instance.name}' has been deactivated."},
            status=status.HTTP_200_OK,
        )


class CompanyDashboardView(CompanyFilterMixin, APIView):
    """
    GET /api/companies/<id>/dashboard/
    Returns summary stats for the company.
    Admin can call for any company; Manager only for their own.
    """
    permission_classes = [IsAdminOrManager]

    def get_company_id_from_url(self):
        return self.kwargs.get("company_id")

    def get(self, request, company_id):
        try:
            company = Company.objects.get(pk=company_id)
        except Company.DoesNotExist:
            return Response({"detail": "Company not found."}, status=status.HTTP_404_NOT_FOUND)

        managers = company.managers.filter(is_active=True)

        data = {
            "company": CompanySerializer(company).data,
            "stats": {
                "total_managers": managers.count(),
                "active_managers": managers.filter(is_active=True).count(),
            },
        }
        return Response(data)
