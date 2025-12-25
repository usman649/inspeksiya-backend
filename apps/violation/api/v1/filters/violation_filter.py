import django_filters
from apps.violation.models import Violation


class ViolationFilter(django_filters.FilterSet):
    inspector = django_filters.NumberFilter(field_name="facility__inspector__id")
    facility = django_filters.NumberFilter(field_name="facility__id")
    violation_type = django_filters.ChoiceFilter(
        field_name="violation_type", choices=Violation.ViolationType.choices
    )
    violation_status = django_filters.ChoiceFilter(
        field_name="violation_status", choices=Violation.ViolationStatus.choices
    )
    region = django_filters.NumberFilter(field_name="facility__region__id")
    city = django_filters.NumberFilter(field_name="facility__city__id")

    class Meta:
        model = Violation
        fields = [
            "inspector",
            "facility",
            "violation_type",
            "region",
            "city",
            "violation_status",
        ]


class ViolationRegionFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(
        field_name="facility__city__region__name", lookup_expr="icontains"
    )

    start_date = django_filters.IsoDateTimeFilter(
        field_name="created_at", lookup_expr="gte", label="Start date"
    )

    end_date = django_filters.IsoDateTimeFilter(
        field_name="created_at", lookup_expr="lte", label="End date"
    )

    class Meta:
        model = Violation
        fields = ["search", "start_date", "end_date"]
