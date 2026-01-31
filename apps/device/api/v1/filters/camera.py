import django_filters
from django.db.models import Q

from apps.device.models import CameraVPN


class CameraVPNFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(method="search_filter")
    user = django_filters.NumberFilter(field_name="user__id")
    facility = django_filters.NumberFilter(field_name="facility__id")
    region = django_filters.NumberFilter(field_name="facility__region__id")
    city = django_filters.NumberFilter(field_name="facility__city__id")
    camera_vpn_type = django_filters.ChoiceFilter(
        field_name="camera_vpn_type", choices=CameraVPN.CameraVPNType.choices
    )

    class Meta:
        model = CameraVPN
        fields = [
            "search",
            "user",
            "facility",
            "region",
            "city",
            "camera_vpn_type",
        ]

    def search_filter(self, queryset, name, value):
        filters = Q(name__icontains=value) | Q(address__icontains=value)

        return queryset.filter(filters)


class CameraVPNMapFilter(django_filters.FilterSet):
    region = django_filters.NumberFilter(field_name="facility__region__id")

    class Meta:
        model = CameraVPN
        fields = ["region"]
