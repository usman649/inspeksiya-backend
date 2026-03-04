import django_filters
from django.db.models import Q

from apps.device.api.v1.serializers.camera import CameraVPNUrlActiveSerializer
from apps.device.models import CameraVPN, CameraVPNUrl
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

    class Meta:
        model = CameraVPNUrl
        fields = ["search", "user", "facility", "region", "city", "status"]

    def search_filter(self, queryset, name, value):
        return queryset.filter(
            Q(camera_vpn_type__icontains=value) |
            Q(url__icontains=value) |
            Q(camera_vpn__name__icontains=value)
        )

    @classmethod
    def filter_json(cls, data_list, query_params):
        facility_id = query_params.get('facility')
        status = query_params.get('status')
        region_id = query_params.get('region')
        city_id = query_params.get('city')

        items = data_list
        if facility_id:
            items = [i for i in items if str(i.get('facility')) == str(facility_id)]
        if status:
            items = [i for i in items if str(i.get('status')).lower() == str(status).lower()]
        if region_id or city_id:
            facility_qs = Facility.objects.all()
            if region_id:
                facility_qs = facility_qs.filter(region_id=region_id)
            if city_id:
                facility_qs = facility_qs.filter(city_id=city_id)
            allowed_facility_ids = list(facility_qs.values_list('id', flat=True))
            items = [i for i in items if i.get('facility') in allowed_facility_ids]

        return items

class CameraVPNMapFilter(django_filters.FilterSet):
    region = django_filters.NumberFilter(field_name="facility__region__id")

    class Meta:
        model = CameraVPN
        fields = ["region"]
