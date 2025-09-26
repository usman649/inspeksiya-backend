import django_filters
from apps.object.models import BuildingObject
class BuildingObjectFilter(django_filters.FilterSet):
    inspector = django_filters.NumberFilter(field_name="inspector__id")
    city = django_filters.NumberFilter(field_name="city__id")
    name = django_filters.CharFilter(field_name="name", lookup_expr="icontains")
    building_object_type = django_filters.ChoiceFilter(field_name="building_object_type", choices=BuildingObject.BuildingObjectType.choices)
    building_type = django_filters.ChoiceFilter(field_name="building_type", choices=BuildingObject.BuildingType.choices)
    status = django_filters.ChoiceFilter(field_name="status", choices=BuildingObject.BuildingObjectStatus.choices)
    
    class Meta:
        model = BuildingObject
        fields = ['inspector', 'city', 'name', 'building_object_type', 'building_type', 'status']
