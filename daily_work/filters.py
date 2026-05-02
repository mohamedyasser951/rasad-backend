import django_filters
from .models import DailyWork


class DailyWorkFilter(django_filters.FilterSet):
    contractor_id = django_filters.NumberFilter(field_name="contractor__id")
    status = django_filters.ChoiceFilter(choices=DailyWork.STATUS_CHOICES)
    work_date = django_filters.DateFilter()
    work_date_after = django_filters.DateFilter(field_name="work_date", lookup_expr="gte")
    work_date_before = django_filters.DateFilter(field_name="work_date", lookup_expr="lte")
    created_at_after = django_filters.DateFilter(field_name="created_at", lookup_expr="date__gte")

    class Meta:
        model = DailyWork
        fields = ["contractor_id", "status", "work_date"]
