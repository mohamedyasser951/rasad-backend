"""
Shared utilities: error handler, response helpers, soft-delete mixin.
"""
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status


def custom_exception_handler(exc, context):
    """Wraps DRF errors in a consistent {detail, errors} envelope."""
    response = exception_handler(exc, context)

    if response is not None:
        data = {
            "status": "error",
            "status_code": response.status_code,
            "detail": response.data.get("detail", str(exc)) if isinstance(response.data, dict) else str(exc),
        }
        if isinstance(response.data, dict) and "detail" not in response.data:
            data["errors"] = response.data
        response.data = data

    return response


def success_response(data=None, message="", status_code=status.HTTP_200_OK):
    payload = {"status": "success", "message": message}
    if data is not None:
        payload["data"] = data
    return Response(payload, status=status_code)


class SoftDeleteMixin:
    """Mixin for soft-delete: sets is_deleted=True instead of hard delete."""
    def perform_destroy(self, instance):
        instance.is_deleted = True
        instance.save(update_fields=["is_deleted"])
