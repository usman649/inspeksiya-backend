import django_filters
from apps.core.models import Log
from datetime import datetime, time
from apps.authentication.models import User


class LogFilter(django_filters.FilterSet):
    user = django_filters.NumberFilter(field_name="user__id")
    log_type = django_filters.ChoiceFilter(
        field_name="log_type", choices=Log.LogType.choices
    )
    method = django_filters.ChoiceFilter(
        field_name="method", choices=Log.Method.choices
    )
    start_date = django_filters.DateTimeFilter(
        field_name="created_at", method="filter_start_date", label="Start date"
    )
    end_date = django_filters.DateTimeFilter(
        field_name="created_at", method="filter_end_date", label="End date"
    )
    is_integration = django_filters.BooleanFilter(method="is_integration_filter")

    class Meta:
        model = Log
        fields = ["user", "log_type"]

    def filter_start_date(self, queryset, name, value):
        if isinstance(value, datetime):
            start_of_day = datetime.combine(value.date(), time.min)
            return queryset.filter(created_at__gte=start_of_day)
        return queryset

    def filter_end_date(self, queryset, name, value):
        if isinstance(value, datetime):
            end_of_day = datetime.combine(value.date(), time.max)
            return queryset.filter(created_at__lte=end_of_day)
        return queryset

    def is_integration_filter(self, queryset, name, value):
        user = self.request.user
        if value in ("1", "true", "True", True, 1):
            actions = [Log.Action.INTEGRATION]

            if user.role in (User.UserRoles.SUPERADMIN,):
                actions.append(Log.Action.INTEGRATION_ERROR)

            return queryset.filter(action__in=actions)
        elif value in ("0", "false", "False", False, 0):
            return queryset.filter(
                action__in=[
                    Log.Action.ADD,
                    Log.Action.UPDATE,
                    Log.Action.DELETE,
                    Log.Action.DETACH_INSPECTOR,
                    Log.Action.SYNC_BODY_CAMERA,
                    Log.Action.SHAFFOF_FACILITY,
                    Log.Action.SHAFFOF_USER,
                    Log.Action.ASSIGN_TABLET,
                    Log.Action.ASSIGN_BODY_CAMERA,
                ]
            )
        return queryset
