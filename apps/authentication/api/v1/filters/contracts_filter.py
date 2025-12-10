from django_filters import rest_framework as filters
from apps.authentication.models import EmploymentContract, UniversalDocument
from django.db.models import Q


class EmploymentContractListFilter(filters.FilterSet):
    search = filters.CharFilter(method="filter_search", label="Search")
    user = filters.NumberFilter(field_name="user__id")
    start_date = filters.DateTimeFilter(
        field_name="start_date", lookup_expr="gte", label="Start date"
    )
    end_date = filters.DateTimeFilter(
        field_name="end_date", lookup_expr="lte", label="End date"
    )

    class Meta:
        model = EmploymentContract
        fields = (
            "start_date",
            "end_date",
            "is_end_time",
            "search",
            "rate",
            "contract_type",
        )

    def filter_search(self, queryset, name, value):

        if not value:
            return queryset
        return queryset.filter(
            Q(user__full_name__icontains=value) | Q(order_number__icontains=value)
        )


class UniversalDocumentFilter(filters.FilterSet):
    search = filters.CharFilter(method="filter_search", label="Search")
    start_date = filters.DateTimeFilter(
        field_name="created_at", lookup_expr="gte", label="Start date"
    )
    end_date = filters.DateTimeFilter(
        field_name="created_at", lookup_expr="lte", label="End date"
    )

    class Meta:
        model = UniversalDocument
        fields = (
            "start_date",
            "end_date",
            "doc_type",
            "search",
        )

    def filter_search(self, queryset, name, value):

        if not value:
            return queryset
        return queryset.filter(
            Q(user__full_name__icontains=value) | Q(order_number__icontains=value)
        )
