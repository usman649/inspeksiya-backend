from rest_framework import serializers

from apps.authentication.models import User
from apps.device.api.v1.serializers.camera import CameraResponseSerializer
from apps.object.models import (
    Facility,
    Region,
    City,
    FacilityFile,
    FacilityStatus,
    Organization,
    Application,
    Conclution,
)
from apps.authentication.api.v1.serializers.user import UserGetSerializer
from datetime import datetime, timedelta
from apps.core.exceptions import (
    ConclutionCommentExistException,
    ConclutionCommentWriteTimeException,
)


class ConclutionCreateSerializer(serializers.ModelSerializer):
    inspector = serializers.SlugRelatedField(
        slug_field="user_additional_informations__shaffof_id",
        queryset=User.objects.all(),
    )
    facility = serializers.SlugRelatedField(
        slug_field="shaffof_facility_id", queryset=Facility.objects.all()
    )

    class Meta:
        model = Conclution
        fields = ("id", "inspector", "facility")


class ObjectStatisticsSerializer(serializers.Serializer):
    facility_quantity = serializers.IntegerField()
    regions_facility_quantity = serializers.ListField()


class RegionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Region
        fields = ("id", "name", "shaffof_region_id")


class CitySerializer(serializers.ModelSerializer):
    region = RegionSerializer(read_only=True)

    class Meta:
        model = City
        fields = ("id", "name", "region", "shaffof_city_id")


class CityCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = City
        fields = ("id", "name", "region", "shaffof_city_id")
        read_only_fields = ("region",)


class FacilityShortSerializer(serializers.ModelSerializer):
    city = CitySerializer(read_only=True)

    class Meta:
        model = Facility
        fields = (
            "id",
            "city",
            "name",
            "square",
            "storeys_number",
            "facility_ownership",
            "facility_type",
            "latitude",
            "longitude",
            "address",
            "status",
        )


class ConclutionSerializer(serializers.ModelSerializer):
    inspector = UserGetSerializer(read_only=True)
    compliance = UserGetSerializer(read_only=True)
    facility = FacilityShortSerializer(read_only=True)

    class Meta:
        model = Conclution
        fields = (
            "id",
            "inspector",
            "compliance",
            "facility",
            "created_at",
            "ended_at",
            "is_viewed",
        )


class ConclutionDetailSerializer(serializers.ModelSerializer):
    inspector = UserGetSerializer(read_only=True)
    compliance = UserGetSerializer(read_only=True)
    facility = FacilityShortSerializer(read_only=True)

    class Meta(ConclutionSerializer.Meta):
        fields = ConclutionSerializer.Meta.fields + ("comment",)


class ConclutionUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Conclution
        fields = ("comment",)

    def validate(self, attrs):
        if self.instance.comment:
            raise ConclutionCommentExistException()
        elif not self.instance.ended_at:
            return attrs
        elif attrs.get("comment") and (
            self.instance.ended_at + timedelta(minutes=30) < datetime.now()
        ):
            raise ConclutionCommentWriteTimeException()
        return attrs


class ConclutionShaffofFinishedSerializer(serializers.ModelSerializer):
    inspector = serializers.SlugRelatedField(
        slug_field="user_additional_informations__shaffof_id",
        queryset=User.objects.all(),
    )

    class Meta:
        model = Conclution
        fields = ("inspector",)


class FacilityMapSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    latitude = serializers.FloatField()
    longitude = serializers.FloatField()


class FacilityCreateUpdateSerializer(FacilityShortSerializer):
    city = serializers.PrimaryKeyRelatedField(
        queryset=City.objects.all(),
    )
    inspector = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.filter(role=User.UserRoles.INSPECTOR)
    )

    class Meta(FacilityShortSerializer.Meta):
        fields = FacilityShortSerializer.Meta.fields + ("inspector", "city")


class FacilityFileSerializer(serializers.ModelSerializer):
    class Meta:
        model = FacilityFile
        fields = ("id", "file", "doc_type")


class FacilityFileSerializerCreateUpdateSerializer(FacilityFileSerializer):
    class Meta(FacilityFileSerializer.Meta):
        fields = FacilityFileSerializer.Meta.fields + ("facility",)
        read_only_fields = ("facility",)


class FacilityStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = FacilityStatus
        fields = ("id", "status", "name", "start_date", "end_date")


class FacilityStatusCreateUpdateSerializer(FacilityStatusSerializer):
    class Meta(FacilityStatusSerializer.Meta):
        fields = FacilityStatusSerializer.Meta.fields + ("facility",)
        read_only_fields = ("facility",)


class OrganizationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Organization
        fields = ("id", "name", "type", "inn", "director_full_name", "address")


class OrganizationCreateUpdateSerializer(OrganizationSerializer):
    class Meta(OrganizationSerializer.Meta):
        fields = OrganizationSerializer.Meta.fields + ("facility",)
        read_only_fields = ("facility",)


class FacilityDetailSerializer(FacilityShortSerializer):
    files = FacilityFileSerializer(many=True, read_only=True)
    facility_status = FacilityStatusSerializer(many=True, read_only=True)
    responsible_organizations = OrganizationSerializer(
        many=True,
        read_only=True,
    )
    inspector = UserGetSerializer(read_only=True)
    body_url = serializers.SerializerMethodField()
    cameras = CameraResponseSerializer(read_only=True, many=True)

    class Meta(FacilityShortSerializer.Meta):
        fields = FacilityShortSerializer.Meta.fields + (
            "files",
            "facility_status",
            "responsible_organizations",
            "inspector",
            "body_url",
            "cameras",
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


class SyncCreateUpdateSerializer(serializers.Serializer):
    shaffof_id = serializers.IntegerField(required=True)


class ApplicationListSerializer(serializers.ModelSerializer):
    inspector = UserGetSerializer(read_only=True)
    district = CitySerializer(read_only=True)

    class Meta:
        model = Application
        fields = (
            "id",
            "application_type",
            "task_id",
            "district",
            "task_id",
            "status",
            "deadline",
            "inspector",
        )


class ApplicationDetailSerializer(serializers.ModelSerializer):
    district = CitySerializer(read_only=True)
    inspector = UserGetSerializer(read_only=True)
    external_data = serializers.SerializerMethodField()

    class Meta:
        model = Application
        fields = "__all__"

    def get_external_data(self, obj):
        external_data = {
            "task_ids": [226316023, 226321003, 146316003],
            "funding_source": {
                "id": 2,
                "name": "Buyurtmachi",
                "description": "Buyurtmachining o'z mablag'lari hisobidan",
            },
            "monitoring_object": {
                "id": 179238,
                "name": "Yangiariq tumani 23-son maktab  (Hojatxona)",
                "gnk_id": "2501332330101003",
                "project_type_id": 11,
                "end_term_work_days": "45",
            },
            "price_supervision_service": "55245872.03",
            "sphere": {
                "id": 57,
                "name_uz": "Ko'p xonadonli uy-joylar",
            },
            "program": {
                "id": 11,
                "name_uz": "Investitsiya dasturi 2023 PQ-465",
            },
            "administrative_files": [
                {"url": "https://api-test.uz"},
            ],
            "object_type": {"id": 2, "name": "Bino", "description": "Bino Inshoat"},
            "lawyer_status": {"id": 2, "name": "Yangi"},
            "images": [{"url": "https://api-test.uz"}],
            "blocks": [
                {
                    "id": 88252,
                    "name": "A",
                    "mode": {"id": 1, "name": "Bino"},
                    "type": {"id": 3, "name": "Savdo va xizmat ko'rsatish binosi"},
                    "block_number": "32131",
                    "floor": "2",
                    "construction_area": "206",
                    "count_apartments": "59",
                    "height": 34.13,
                    "length": 32.13,
                    "status": True,
                    "accepted": False,
                    "appearance_type": "light",
                    "selected_work_type": True,
                    "end_date": "-",
                    "task_id": "-",
                    "block_unique_id": "1231",
                }
            ],
            "supervisors": [
                {
                    "id": 557404,
                    "role": {"id": 6, "name": "Texnik nazorat"},
                    "organization_name": '"KARJI-PLAST" MChJ',
                    "fish": "GANIYEV FERUZ TOXIRJONOVICH",
                    "phone_number": "998904931002",
                }
            ],
            "rekvizit": {
                "id": 2,
                "name": "Jizzax viloyati Qurilish sohasida nazorat inspeksiyasi",
            },
            "expertise_files": [
                {"url": "https://api-test.uz"},
            ],
            "user_files": [
                {"url": "https://api-test.uz"},
            ],
        }
        return external_data


class ConclutionInspectorCountSerializer(serializers.Serializer):
    inspector_full_name = serializers.CharField()
    total = serializers.IntegerField()

    def to_representation(self, instance):
        return {instance["inspector_full_name"]: instance["total"]}


class ApplicationNewStatusCountListSerializer(serializers.Serializer):
    registration = serializers.IntegerField()
    re_registration = serializers.IntegerField()
    commissioning = serializers.IntegerField()


class ApplicationRegionCountListSerializer(serializers.Serializer):
    region = serializers.CharField()
    total = serializers.IntegerField()

    def to_representation(self, instance):
        return {instance["region"]: instance["total"]}
