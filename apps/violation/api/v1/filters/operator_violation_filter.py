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
    is_archived = django_filters.BooleanFilter(method="filter_archived")

    class Meta:
        model = OperatorViolation
        fields = [
            "inspector",
            "facility",
            "operator_violation_type",
            "region",
        ]

    def filter_archived(self, queryset, name, value):
        truth = {"1", "true", "True", 1, True}
        if value in truth:
            return queryset.filter(
                operator_violation_status__in=[
                    OperatorViolation.OperatorViolationStatus.IN_PROCESS,
                    OperatorViolation.OperatorViolationStatus.CANCELED,
                    OperatorViolation.OperatorViolationStatus.RESOLVED,
                ]
            )
        return queryset
