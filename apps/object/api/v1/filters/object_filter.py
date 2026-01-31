import django_filters

from apps.object.models import (
    Facility,
    Conclution,
    CommissioningApplication,
    Customer,
)
from datetime import datetime, time
from django.db.models import Q, Count
from django.utils import timezone
from datetime import timedelta


class FacilityFilter(django_filters.FilterSet):
    inspector = django_filters.NumberFilter(field_name="inspector__id")
    region = django_filters.NumberFilter(field_name="region__id")
    city = django_filters.NumberFilter(field_name="city__id")
    facility_status = django_filters.ChoiceFilter(
        choices=Facility.FacilityStatusType.choices,
        method="filter_facility_status",
        label="Facility status",
    )
    search = django_filters.CharFilter(method="search_filter")
    is_archived = django_filters.BooleanFilter(method="filter_archived")
    funding_source = django_filters.NumberFilter(method="filter_funding_source")
    is_camera = django_filters.BooleanFilter(method="filter_is_camera")
    customer = django_filters.NumberFilter(field_name="customer__id")
    is_shaffof = django_filters.BooleanFilter(field_name="is_shaffof")

    class Meta:
        model = Facility
        fields = ["inspector", "region", "city", "is_camera", "customer"]

    def filter_facility_status(self, queryset, name, value):
        return queryset.filter(status=value)

    def search_filter(self, queryset, name, value):
        filters = Q(name__icontains=value) | Q(task_id__icontains=value)
        return queryset.filter(filters)

    def filter_archived(self, queryset, name, value):
        if value in ("1", "true", "True", True, 1):
            return queryset.filter(
                status__in=[
                    Facility.FacilityStatusType.FINISHED,
                    Facility.FacilityStatusType.CANCELLED,
                ]
            )
        elif value in ("0", "false", "False", False, 0):
            return queryset.filter(
                status__in=[
                    Facility.FacilityStatusType.IN_PROCESS,
                    Facility.FacilityStatusType.FREEZED,
                    Facility.FacilityStatusType.STOPPED,
                ]
            )
        return queryset

    def filter_funding_source(self, queryset, name, value):
        return queryset.filter(funding_source__id=int(value))

    def filter_is_camera(self, queryset, name, value):
        queryset = queryset.annotate(
            camera_count=Count("cameras", filter=Q(cameras__is_active=True)),
            camera_vpn_count=Count(
                "cameras_vpn_facility",
                filter=Q(cameras_vpn_facility__is_active=True)
                & ~Q(cameras_vpn_facility__urls=[]),
                distinct=True,
            ),
        )
        if value:
            return queryset.filter(Q(camera_count__gte=1) | Q(camera_vpn_count__gte=1))
        return queryset.filter(Q(camera_count=0) & Q(camera_vpn_count=0))


class FacilityMapFilter(django_filters.FilterSet):
    region = django_filters.NumberFilter(field_name="region__id")

    class Meta:
        model = Facility
        fields = ["region"]


class ApplicationTypeFilter(django_filters.FilterSet):
    inspector = django_filters.NumberFilter(field_name="inspector__id")
    application_type = django_filters.ChoiceFilter(
        field_name="facility_application_type",
        choices=Facility.FacilityApplicationType.choices,
    )
    application_status = django_filters.ChoiceFilter(
        choices=Facility.FacilityApplicationStatusType.choices,
        method="get_application_status",
        label="Facility application status",
    )
    region = django_filters.NumberFilter(field_name="region__id")
    city = django_filters.NumberFilter(field_name="city__id")
    search = django_filters.CharFilter(method="search_filter")

    class Meta:
        model = Facility
        fields = ["region", "city", "facility_application_type", "inspector"]

    def get_application_status(self, queryset, name, value):
        return queryset.filter(application_status=value)

    def search_filter(self, queryset, name, value):
        filters = Q(object_name__icontains=value) | Q(task_id__icontains=value)
        return queryset.filter(filters)


class ConclutionInspectorFilter(django_filters.FilterSet):
    inspector = django_filters.NumberFilter(field_name="inspector__id")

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
        fields = ["search", "start_date", "end_date", "inspector"]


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
    start_date = django_filters.DateTimeFilter(
        field_name="created_at", method="filter_start_date", label="Start date"
    )
    end_date = django_filters.DateTimeFilter(
        field_name="created_at", method="filter_end_date", label="End date"
    )

    class Meta:
        model = Facility
        fields = ["start_date", "end_date"]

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


class ConclutionFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(method="search_filter")
    inspector = django_filters.NumberFilter(field_name="inspector__id")
    compliance = django_filters.NumberFilter(field_name="compliance__id")
    facility = django_filters.NumberFilter(field_name="facility__id")
    region = django_filters.NumberFilter(field_name="facility__region__id")
    start_date = django_filters.DateTimeFilter(
        field_name="created_at", method="filter_start_date", label="Start date"
    )
    end_date = django_filters.DateTimeFilter(
        field_name="created_at", method="filter_end_date", label="End date"
    )
    is_archived = django_filters.BooleanFilter(method="filter_archived")

    class Meta:
        model = Conclution
        fields = [
            "search",
            "inspector",
            "compliance",
            "facility",
            "start_date",
            "end_date",
        ]

    def search_filter(self, queryset, name, value):
        return queryset.filter(
            Q(inspector__full_name__icontains=value)
            | Q(compliance__full_name__icontains=value)
            | Q(facility__name__icontains=value)
        )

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

    def filter_archived(self, queryset, name, value):
        now = timezone.now()

        archived_condition = Q(ended_at__lt=now - timedelta(minutes=30)) | Q(
            is_viewed=True
        )

        if value in ("1", "true", "True", True, 1):
            return queryset.filter(archived_condition)
        elif value in ("0", "false", "False", False, 0):
            return queryset.exclude(archived_condition)
        return queryset


class CommissioningApplicationFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(method="search_application")
    status = django_filters.ChoiceFilter(
        field_name="status",
        choices=CommissioningApplication.CommissioningApplicationStatus.choices,
    )
    region = django_filters.NumberFilter(field_name="region__id")
    is_archived = django_filters.BooleanFilter(method="filter_archived")

    class Meta:
        model = CommissioningApplication
        fields = ["search", "status", "region", "is_archived"]

    def filter_archived(self, queryset, name, value):
        base_status = CommissioningApplication.CommissioningApplicationStatus
        statuses = [
            base_status.PERMIT_ISSUED,
            base_status.INSPECTION_REJECTED,
            base_status.ORGANIZATION_REJECTED,
            base_status.CANCELED,
        ]
        if value in ("1", "true", "True", True, 1):
            return queryset.filter(status__in=statuses)
        elif value in ("0", "false", "False", False, 0):
            return queryset.exclude(status__in=statuses)
        return queryset

    def search_application(self, queryset, name, value):
        if not value:
            return queryset

        return queryset.filter(
            Q(customer__icontains=value) | Q(task_id__icontains=value)
        )


class CustomerFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(method="search_customer")

    class Meta:
        model = Customer
        fields = ["search"]

    def search_customer(self, queryset, name, value):
        queries = Q(organization_name__icontains=value)

        if value.isdigit():
            queries |= Q(identification_number=int(value))

        return queryset.filter(queries)
