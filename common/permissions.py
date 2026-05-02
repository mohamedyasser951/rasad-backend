"""
Role-based permission classes for Rasad.
"""
from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsAdmin(BasePermission):
    """Full access – admin role only."""
    message = "يجب أن تكون مشرفاً للقيام بهذا الإجراء."

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == "admin")


class IsManager(BasePermission):
    """Admin or manager role."""
    message = "يجب أن تكون مديراً أو مشرفاً للقيام بهذا الإجراء."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role in ("admin", "manager")
        )


class IsUser(BasePermission):
    """Any authenticated user (admin, manager, or user)."""
    message = "يجب تسجيل الدخول للقيام بهذا الإجراء."

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated)


class IsAdminOrReadOnly(BasePermission):
    """Admin can write; anyone authenticated can read."""
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.method in SAFE_METHODS:
            return True
        return request.user.role == "admin"


class IsManagerOrReadOnly(BasePermission):
    """Manager/admin can write; authenticated users can read."""
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.method in SAFE_METHODS:
            return True
        return request.user.role in ("admin", "manager")


class IsOwnerOrAdmin(BasePermission):
    """Object-level: owner or admin can access."""
    def has_object_permission(self, request, view, obj):
        if request.user.role == "admin":
            return True
        return obj.created_by == request.user
