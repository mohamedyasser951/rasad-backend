"""
Custom DRF permissions for multi-tenant RBAC.
"""
from rest_framework.permissions import BasePermission


class IsAdmin(BasePermission):
    """Allow access only to users with role=admin."""
    message = "You must be an Admin to perform this action."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.is_admin
        )


class IsManager(BasePermission):
    """Allow access only to users with role=manager."""
    message = "You must be a Manager to perform this action."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.is_manager
        )


class IsAdminOrManager(BasePermission):
    """Allow access to both Admin and Manager users."""

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role in ("admin", "manager")
        )


class BelongsToCompany(BasePermission):
    """
    Object-level permission: Manager can only access objects
    that belong to their own company.

    The view must set `company_field` (default: 'company_id') to indicate
    which field on the object to compare.
    """
    message = "Access denied. You can only access data within your company."

    def has_object_permission(self, request, view, obj):
        user = request.user
        if not user.is_authenticated:
            return False
        if user.is_admin:
            return True  # Admin sees everything
        # Manager: enforce company isolation
        company_field = getattr(view, "company_field", "company_id")
        obj_company_id = getattr(obj, company_field, None)
        return str(obj_company_id) == str(user.company_id)
