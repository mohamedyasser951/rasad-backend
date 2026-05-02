import django_filters
from .models import Contractor


class ContractorFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(lookup_expr="icontains")
    classification = django_filters.ChoiceFilter(choices=Contractor.CLASSIFICATION_CHOICES)
    is_active = django_filters.BooleanFilter()

    class Meta:
        model = Contractor
        fields = ["name", "classification", "is_active"]
