import django_filters
from django.db.models import Q
from apps.authentication.models import User


class UserFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(method="filter_search")
    role = django_filters.ChoiceFilter(
        field_name="role", choices=User.UserRoles.choices
    )
    region = django_filters.NumberFilter(field_name="region__id")
    city = django_filters.NumberFilter(field_name="city__id")
    is_contracted = django_filters.BooleanFilter(method="filter_is_contracted")
    is_active = django_filters.BooleanFilter(field_name="is_active")

    class Meta:
        model = User
        fields = ["search", "role", "region", "city", "is_active"]

    def filter_search(self, queryset, name, value):
        return queryset.filter(
            Q(username__icontains=value)
            | Q(full_name__icontains=value)
            | Q(phone_number__icontains=value)
        )

    def filter_is_contracted(self, queryset, name, value):
        if value:
            return queryset.filter(user_contracts__isnull=False)
        return queryset.filter(user_contracts__isnull=True)
