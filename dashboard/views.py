"""
Dashboard view – aggregated KPIs for the main dashboard page.
Maps to: DashboardPage.jsx (normalizeKpis + map markers).
"""
from django.db.models import Count, Q
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema

from common.permissions import IsUser
from reports.models import Report
from contractors.models import Contractor
from daily_work.models import DailyWork


@extend_schema(tags=["Dashboard"], summary="KPI لوحة التحكم الرئيسية")
class DashboardView(APIView):
    permission_classes = [IsUser]

    def get(self, request):
        today = timezone.now().date()

        total_reports = Report.objects.filter(is_deleted=False).count()
        daily_reports = Report.objects.filter(is_deleted=False, created_at__date=today).count()
        active_contractors = Contractor.objects.filter(is_deleted=False, is_active=True).count()
        pending_daily_work = DailyWork.objects.filter(is_deleted=False, status="pending").count()

        # Status breakdown
        status_breakdown = (
            Report.objects.filter(is_deleted=False)
            .values("status")
            .annotate(count=Count("id"))
        )

        # Type breakdown
        type_breakdown = (
            Report.objects.filter(is_deleted=False)
            .values("type")
            .annotate(count=Count("id"))
        )

        # Recent map markers
        map_points = list(
            Report.objects.filter(is_deleted=False, latitude__isnull=False, longitude__isnull=False)
            .values("id", "report_number", "location_name", "latitude", "longitude", "status", "type")
            .order_by("-created_at")[:100]
        )

        # Alerts (contractors near suspension)
        at_risk = (
            Contractor.objects.filter(is_deleted=False, is_active=True)
            .annotate(violation_count=Count("reports", filter=Q(reports__status="violation")))
            .filter(violation_count__gte=3)
            .values("id", "name", "violation_count")
        )

        return Response({
            "status": "success",
            "data": {
                "kpis": {
                    "total_reports": total_reports,
                    "daily_reports": daily_reports,
                    "active_contractors": active_contractors,
                    "pending_daily_work": pending_daily_work,
                },
                "status_breakdown": list(status_breakdown),
                "type_breakdown": list(type_breakdown),
                "map_points": map_points,
                "at_risk_contractors": list(at_risk),
            },
        })
