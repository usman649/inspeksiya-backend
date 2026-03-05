import django_filters
from django.db.models import Q

from apps.device.models import CameraVPN, CameraVPNUrl


class CameraVPNFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(method="search_filter")
    user = django_filters.NumberFilter(field_name="user__id")
    facility = django_filters.NumberFilter(field_name="facility__id")
    region = django_filters.NumberFilter(field_name="facility__region__id")
    city = django_filters.NumberFilter(field_name="facility__city__id")

    class Meta:
        model = CameraVPN
        fields = [
            "search",
            "user",
            "facility",
            "region",
            "city",
        ]

    def search_filter(self, queryset, name, value):
        filters = Q(name__icontains=value) | Q(address__icontains=value)

        return queryset.filter(filters)


class CameraVPNMapFilter(django_filters.FilterSet):
    region = django_filters.NumberFilter(field_name="facility__region__id")

    class Meta:
        model = CameraVPN
        fields = ["region"]

class CameraVPNUrlFilter(django_filters.FilterSet):
    start_date = django_filters.DateTimeFilter(field_name="created_at", lookup_expr="gte", label="Start Date")
    end_date = django_filters.DateTimeFilter(field_name="created_at", lookup_expr="lte", label="End Date")

    class Meta:
        model = CameraVPNUrl
        fields = ["start_date", "end_date"]
