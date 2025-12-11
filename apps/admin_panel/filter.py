from django.contrib import admin
from apps.object.models import Facility


class FacilityTypeGroupFilter(admin.SimpleListFilter):
    title = "Facility type group"
    parameter_name = "facility_group"

    def lookups(self, request, model_admin):
        return [
            ("application_group", "Applications"),
            ("facility_group", "Facilities"),
        ]

    def queryset(self, request, queryset):
        value = self.value()
        if value == "application_group":
            return queryset.filter(
                facility_application_type__in=[
                    Facility.FacilityApplicationType.REGISTRATION,
                    Facility.FacilityApplicationType.RE_REGISTRATION,
                    Facility.FacilityApplicationType.COMMISSIONING,
                ]
            )
        if value == "facility_group":
            return queryset.filter(
                facility_application_type=Facility.FacilityApplicationType.FACILITY
            )
        return queryset
