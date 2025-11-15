import django_filters
from apps.violation.models import OperatorViolation


class OperatorViolationFilter(django_filters.FilterSet):
    search = django_filters.NumberFilter(field_name="facility__task_id")
    inspector = django_filters.NumberFilter(field_name="inspector__id")
    facility = django_filters.NumberFilter(field_name="facility__id")
    operator_violation_type = django_filters.ChoiceFilter(
        field_name="operator_violation_type",
        choices=OperatorViolation.OperatorViolationType.choices,
    )
    operator_violation_status = django_filters.ChoiceFilter(
        field_name="operator_violation_status",
        choices=OperatorViolation.OperatorViolationStatus.choices,
    )
    region = django_filters.NumberFilter(field_name="facility__region__id")

    class Meta:
        model = OperatorViolation
        fields = [
            "inspector",
            "facility",
            "operator_violation_type",
            "region",
        ]
