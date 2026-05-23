import django_filters
from django.db.models import Q

from apps.device.models import CameraVPN, CameraVPNUrl
from apps.device.api.v1.serializers.camera import CameraVPNUrlActiveSerializer
from apps.object.models import Facility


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

class CameraVPNUrlFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(method="search_filter")
    user = django_filters.NumberFilter(field_name="camera_vpn__user__id")
    facility = django_filters.NumberFilter(field_name="facility")
    region = django_filters.NumberFilter(field_name="camera_vpn__facility__region__id")
    city = django_filters.NumberFilter(field_name="camera_vpn__facility__city__id")
    status = django_filters.CharFilter(field_name="status", lookup_expr='iexact')
    type = django_filters.CharFilter(field_name="type", lookup_expr='iexact')

    class Meta:
        model = CameraVPNUrl
        fields = ["search", "user", "facility", "region", "city", "status", "type"]

    def search_filter(self, queryset, name, value):
        return queryset.filter(
            Q(camera_vpn_type__icontains=value) |
            Q(url__icontains=value) |
            Q(camera_vpn__name__icontains=value)
        )

    def filter_json(data_list, query_params):
        facility_id = query_params.get('facility')
        status = query_params.get('status')
        region_id = query_params.get('region')
        city_id = query_params.get('city')
        type = query_params.get('type')

        allowed_ids = None
        if region_id or city_id:
            qs = Facility.objects.all()
            if city_id: qs = qs.filter(city_id=city_id)
            if region_id: qs = qs.filter(region_id=region_id)
            allowed_ids = set(qs.values_list('id', flat=True))

        filtered_items = []

        for item in data_list:
            facility_f = not facility_id or str(item.get('facility')) == str(facility_id)
            status_f = not status or str(item.get('status')).lower() == str(status).lower()
            type_f = not type or str(item.get('camera_vpn_type')).lower() == str(type).lower()
            region_f = allowed_ids is None or item.get('facility') in allowed_ids

            if facility_f and status_f and region_f and type_f:
                filtered_items.append(item)

        return filtered_items

class CameraVPNMapFilter(django_filters.FilterSet):
    region = django_filters.NumberFilter(field_name="facility__region__id")

    class Meta:
        model = CameraVPN
        fields = ["region"]

class CameraVPNUrlStatisticFilter(django_filters.FilterSet):
    start_date = django_filters.DateTimeFilter(field_name="created_at", lookup_expr="date__gte", label="Start Date")
    end_date = django_filters.DateTimeFilter(field_name="created_at", lookup_expr="date__lte", label="End Date")

    class Meta:
        model = CameraVPNUrl
        fields = ["start_date", "end_date"]
