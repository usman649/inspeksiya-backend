import django_filters
from datetime import time

from apps.authentication.models import Attendance


class AttendanceFilter(django_filters.FilterSet):
    user_full_name = django_filters.CharFilter(method="filter_by_user_full_name")
    status = django_filters.CharFilter(method="filter_by_status")

    class Meta:
        model = Attendance
        fields = ["user_full_name", "status"]

    def filter_by_user_full_name(self, queryset, name, value):
        return queryset.filter(user__full_name__icontains=value)

    def filter_by_status(self, queryset, name, value):
        nine_am = time(9, 0, 59)
        if value == "on_time":
            return queryset.filter(created_at__time__lte=nine_am)
        if value == "late":
            return queryset.filter(created_at__time__gt=nine_am)
        if value == "absent":
            return queryset.none()
        return queryset
