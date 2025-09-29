import django_filters
from apps.authentication.models import User


class UserFilter(django_filters.FilterSet):
    full_name = django_filters.CharFilter(
        field_name="full_name", lookup_expr="icontains"
    )
    phone_number = django_filters.CharFilter(
        field_name="phone_number", lookup_expr="icontains"
    )
    role = django_filters.ChoiceFilter(
        field_name="role", choices=User.UserRoles.choices
    )

    class Meta:
        model = User
        fields = ["full_name", "phone_number", "role"]
