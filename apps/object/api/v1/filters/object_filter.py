import django_filters
from apps.object.models import Facility, Conclution, FacilityStatus


class FacilityFilter(django_filters.FilterSet):
    inspector = django_filters.NumberFilter(field_name="inspector__id")
    region = django_filters.NumberFilter(field_name="region__id")
    city = django_filters.NumberFilter(field_name="city__id")
    name = django_filters.CharFilter(field_name="name", lookup_expr="icontains")
    status = django_filters.ChoiceFilter(
        field_name="facility_status", choices=FacilityStatus.FacilityStatusType.choices
    )

    class Meta:
        model = Facility
        fields = [
            "inspector",
            "region",
            "city",
            "name",
            "facility_status",
        ]


class FacilityMapFilter(django_filters.FilterSet):
    region = django_filters.NumberFilter(field_name="city__region__id")

    class Meta:
        model = Facility
        fields = ["city"]


class ApplicationTypeFilter(django_filters.FilterSet):
    application_type = django_filters.ChoiceFilter(
        field_name="facility_application_type",
        choices=Facility.FacilityApplicationType.choices,
    )

    class Meta:
        model = Facility
        fields = ["facility_application_type"]


class ConclutionInspectorFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(
        field_name="inspector__full_name", lookup_expr="icontains"
    )

    start_date = django_filters.IsoDateTimeFilter(
        field_name="created_at", lookup_expr="gte", label="Start date"
    )

    end_date = django_filters.IsoDateTimeFilter(
        field_name="created_at", lookup_expr="lte", label="End date"
    )

    class Meta:
        model = Conclution
        fields = ["search", "start_date", "end_date"]


class ApplicationRegionFilter(django_filters.FilterSet):
    application_type = django_filters.ChoiceFilter(
        field_name="facility_application_type",
        choices=Facility.FacilityApplicationType.choices,
    )

    search = django_filters.CharFilter(
        field_name="region__name", lookup_expr="icontains"
    )

    start_date = django_filters.IsoDateTimeFilter(
        field_name="created_at", lookup_expr="gte", label="Start date"
    )

    end_date = django_filters.IsoDateTimeFilter(
        field_name="created_at", lookup_expr="lte", label="End date"
    )

    class Meta:
        model = Facility
        fields = ["facility_application_type", "search", "start_date", "end_date"]


class ApplicationCalendarFilter(django_filters.FilterSet):
    start_date = django_filters.IsoDateTimeFilter(
        field_name="created_at", lookup_expr="gte", label="Start date"
    )

    end_date = django_filters.IsoDateTimeFilter(
        field_name="created_at", lookup_expr="lte", label="End date"
    )

    class Meta:
        model = Facility
        fields = ["start_date", "end_date"]
