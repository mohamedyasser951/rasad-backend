"""
CompanyQuerysetMixin
--------------------
The heart of multi-tenant isolation.

Any ViewSet or APIView that inherits this mixin will automatically:
  - Return ALL records for Admin users
  - Return ONLY records scoped to the Manager's company
  - Raise 403 if a Manager tries to access another company's resource
"""
from rest_framework.exceptions import PermissionDenied


class CompanyQuerysetMixin:
    """
    Mixin for views that operate on company-scoped resources.

    The view must define `company_lookup_field` (default: 'company')
    pointing to the FK field on the model that references Company.
    """
    company_lookup_field = "company"

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user

        if user.is_admin:
            return qs  # Admin sees everything

        # Manager: filter to their company only
        if not user.company_id:
            raise PermissionDenied(
                "Your account is not assigned to any company. Contact an Admin."
            )

        filter_kwargs = {self.company_lookup_field: user.company_id}
        return qs.filter(**filter_kwargs)

    def get_object(self):
        obj = super().get_object()
        user = self.request.user

        if user.is_admin:
            return obj

        # Verify object belongs to manager's company
        company_id = getattr(obj, f"{self.company_lookup_field}_id", None)
        if str(company_id) != str(user.company_id):
            raise PermissionDenied(
                "Access denied. This resource does not belong to your company."
            )
        return obj


class CompanyFilterMixin:
    """
    For views where company is identified via URL kwarg (e.g. /companies/<company_id>/...).
    Enforces that Managers can only access their own company's URL.
    """

    def get_company_id_from_url(self):
        return self.kwargs.get("company_pk") or self.kwargs.get("pk")

    def check_company_access(self):
        user = self.request.user
        if user.is_admin:
            return  # Admin: unrestricted

        requested_company_id = self.get_company_id_from_url()
        if requested_company_id and str(requested_company_id) != str(user.company_id):
            raise PermissionDenied(
                "Access denied. You can only access your own company's data."
            )

    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        self.check_company_access()
