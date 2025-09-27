from rest_framework import serializers

from apps.authentication.models import User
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


class BuildingObjectCreateUpdateSerializer(BuildingObjectShortSerializer):
    city = serializers.PrimaryKeyRelatedField(
        queryset=City.objects.all(),
    )
    inspector = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.filter(role=User.UserRoles.INSPECTOR)
    )

    class Meta(BuildingObjectShortSerializer.Meta):
        fields = BuildingObjectShortSerializer.Meta.fields + ("inspector", "city")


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
    files = BuildingObjectFileSerializer(many=True, read_only=True)
    building_objects_status = BuildingObjectStatusSerializer(many=True, read_only=True)
    responsible_organizations = OrganizationSerializer(many=True, read_only=True)
    inspector = UserGetSerializer(read_only=True)
    body_url = serializers.SerializerMethodField()

    class Meta(BuildingObjectShortSerializer.Meta):
        fields = BuildingObjectShortSerializer.Meta.fields + (
            "files",
            "building_objects_status",
            "responsible_organizations",
            "inspector",
            "body_url",
        )

    def get_body_url(self, obj):
        import requests

        account = "res_qdn"
        password = "B123qwe123B!B"
        url = (
            "http://176.96.243.245/StandardApiAction_login.action"
            "?account={}&password={}"
        ).format(account, password)
        try:
            response = requests.get(url, timeout=5)
            data = response.json()
            jsession = data.get("jsession")
            devIdno = 3000185
            return_url = (
                "http://176.96.243.245/808gps/open/hls/index.html"
                "?jsession={}&devIdno={}&lang=en"
            ).format(jsession, devIdno)
            return return_url
        except Exception:
            return None
