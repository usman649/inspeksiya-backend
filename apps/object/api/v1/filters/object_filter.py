import django_filters
from apps.object.models import Facility, Application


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

    class Meta:
        model = Facility
        fields = ["city"]


class ApplicationTypeFilter(django_filters.FilterSet):
    application_type = django_filters.ChoiceFilter(
        field_name="application_type", choices=Application.ApplicationType.choices
    )

    class Meta:
        model = Application
        fields = ["application_type"]
