from rest_framework import serializers
from apps.object.models import (
    BuildingObject,
    Region,
    City,
    BuildingObjectFile,
    BuildingObjectStatus,
    Organization,
)
from apps.authentication.api.v1.serializers.user import UserGetSerializer


class RegionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Region
        fields = ("id", "name")


class CitySerializer(serializers.ModelSerializer):
    region = RegionSerializer(read_only=True)

    class Meta:
        model = City
        fields = ("id", "name", "region")


class BuildingObjectShortSerializer(serializers.ModelSerializer):
    city = CitySerializer(read_only=True)

    class Meta:
        model = BuildingObject
        fields = (
            "id",
            "city",
            "name",
            "square",
            "storeys_number",
            "building_object_type",
            "building_type",
            "latitude",
            "longitude",
            "address",
            "status",
        )


class BuildingObjectFileSerializer(serializers.ModelSerializer):
    class Meta:
        model = BuildingObjectFile
        fields = ("id", "file", "doc_type")


class BuildingObjectStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = BuildingObjectStatus
        fields = ("id", "status", "name", "start_date", "end_date")


class OrganizationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Organization
        fields = ("id", "name", "type", "inn", "director_full_name", "address")


class BuildingDetailSerializer(BuildingObjectShortSerializer):
    files = BuildingObjectFileSerializer(source="files", many=True, read_only=True)
    building_objects_status = BuildingObjectStatusSerializer(
        source="building_objects_status", many=True, read_only=True
    )
    responsible_organizations = OrganizationSerializer(
        source="responsible_organizations", many=True, read_only=True
    )
    inspector = UserGetSerializer(read_only=True)

    class Meta(BuildingObjectShortSerializer.Meta):
        fields = BuildingObjectShortSerializer.Meta.fields + (
            "files",
            "building_objects_status",
            "responsible_organizations",
            "inspector",
        )
