import django_filters
from .models import Report


class ReportFilter(django_filters.FilterSet):
    type = django_filters.ChoiceFilter(choices=Report.REPORT_TYPE_CHOICES)
    status = django_filters.ChoiceFilter(choices=Report.STATUS_CHOICES)
    contractor = django_filters.NumberFilter(field_name="contractor__id")
    created_at_after = django_filters.DateFilter(field_name="created_at", lookup_expr="date__gte")
    created_at_before = django_filters.DateFilter(field_name="created_at", lookup_expr="date__lte")

    class Meta:
        model = Report
        fields = ["type", "status", "contractor", "created_at_after", "created_at_before"]
