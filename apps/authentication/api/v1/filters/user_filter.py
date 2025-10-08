import django_filters
from django.db.models import Q
from apps.authentication.models import User


class UserFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(method="filter_search")
    role = django_filters.ChoiceFilter(
        field_name="role", choices=User.UserRoles.choices
    )

    class Meta:
        model = User
        fields = ["search", "role"]

    def filter_search(self, queryset, name, value):
        return queryset.filter(
            Q(username__icontains=value)
            | Q(full_name__icontains=value)
            | Q(phone_number__icontains=value)
        )
