import django_filters
from apps.object.models import Facility, Application, Conclution


class FacilityFilter(django_filters.FilterSet):
    inspector = django_filters.NumberFilter(field_name="inspector__id")
    city = django_filters.NumberFilter(field_name="city__id")
    name = django_filters.CharFilter(field_name="name", lookup_expr="icontains")
    facility_ownership = django_filters.ChoiceFilter(
        field_name="facility_ownership", choices=Facility.FacilityOwnership.choices
    )
    facility_type = django_filters.ChoiceFilter(
        field_name="facility_type", choices=Facility.FacilityType.choices
    )
    status = django_filters.ChoiceFilter(
        field_name="status", choices=Facility.FacilityStage.choices
    )

    class Meta:
        model = Facility
        fields = [
            "inspector",
            "city",
            "name",
            "facility_ownership",
            "facility_type",
            "status",
        ]


class FacilityMapFilter(django_filters.FilterSet):
    region = django_filters.NumberFilter(field_name="city__region__id")
    camera_region = django_filters.NumberFilter(
        field_name="cameras__facility__city__region__id"
    )

    class Meta:
        model = Facility
        fields = ["city", "camera_region"]


class ApplicationTypeFilter(django_filters.FilterSet):
    application_type = django_filters.ChoiceFilter(
        field_name="application_type", choices=Application.ApplicationType.choices
    )

    class Meta:
        model = Application
        fields = ["application_type"]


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
        field_name="application_type", choices=Application.ApplicationType.choices
    )

    search = django_filters.CharFilter(
        field_name="district__region__name", lookup_expr="icontains"
    )

    start_date = django_filters.IsoDateTimeFilter(
        field_name="created_at", lookup_expr="gte", label="Start date"
    )

    end_date = django_filters.IsoDateTimeFilter(
        field_name="created_at", lookup_expr="lte", label="End date"
    )

    class Meta:
        model = Application
        fields = ["application_type", "search", "start_date", "end_date"]
