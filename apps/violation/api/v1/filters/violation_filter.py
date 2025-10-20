import django_filters
from apps.violation.models import Violation


class ViolationFilter(django_filters.FilterSet):
    inspector = django_filters.NumberFilter(field_name="inspector__id")
    facility = django_filters.NumberFilter(field_name="facility__id")
    is_resolved = django_filters.BooleanFilter(field_name="is_resolved")
    city = django_filters.NumberFilter(field_name="facility__city__id")

    class Meta:
        model = Violation
        fields = ["inspector", "facility", "is_resolved", "city"]
