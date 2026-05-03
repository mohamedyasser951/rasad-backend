import django_filters
from .models import Contractor


class ContractorFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(lookup_expr="icontains")
    is_active = django_filters.BooleanFilter()

    class Meta:
        model = Contractor
        fields = ["name", "is_active"]
