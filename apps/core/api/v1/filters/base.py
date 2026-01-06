import django_filters
from apps.core.models import Log


class LogFilter(django_filters.FilterSet):
    user = django_filters.NumberFilter(field_name="user__id")
    log_type = django_filters.ChoiceFilter(
        field_name="log_type", choices=Log.LogType.choices
    )
    method = django_filters.ChoiceFilter(
        field_name="method", choices=Log.Method.choices
    )

    class Meta:
        model = Log
        fields = ["user", "log_type"]
