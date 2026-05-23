from rest_framework import serializers

from apps.authentication.models import User
from apps.device.api.v1.serializers.camera import (
    CameraResponseSerializer,
    CameraVPNDetailSerializer,
)
from apps.object.models import (
    Facility,
    Region,
    City,
    FacilityFile,
    Organization,
    Conclution,
    FacilitySupervisors,
    FacilityBlocks,
    CommissioningApplication,
    Customer,
)
from apps.authentication.api.v1.serializers.user import UserGetSerializer
from datetime import datetime, timedelta
from apps.core.exceptions import (
    ConclutionCommentExistException,
    ConclutionCommentWriteTimeException,
    ValidationError,
)


class FacilityShaffofSyncParamsSerializer(serializers.Serializer):
    type = serializers.IntegerField(min_value=1, max_value=4, required=True)
    task_id = serializers.CharField(required=True)


class ConclutionCreateSerializer(serializers.ModelSerializer):
    inspector = serializers.SlugRelatedField(
        slug_field="user_additional_informations__shaffof_id",
        queryset=User.objects.all(),
    )
    facility = serializers.CharField()
    facility = serializers.SlugRelatedField(
        slug_field="task_id", queryset=Facility.objects.all()
    )

    class Meta:
        model = Conclution
        fields = ("id", "inspector", "facility")

    def validate_facility(self, value):
        facilities = Facility.objects.filter(task_id=value)

        if not facilities.exists():
            raise serializers.ValidationError(
                f"Facility with task_id={value} not found."
            )

        if len(facilities) > 1:
            facility = facilities.filter(
                facility_application_type=Facility.FacilityApplicationType.FACILITY,
            ).first()
            return facility

        return facilities.first()


class ObjectStatisticsSerializer(serializers.Serializer):
    facility_quantity = serializers.IntegerField()
    facility_with_camera = serializers.IntegerField()
    total_camera_quantity = serializers.IntegerField()
    total_vpn_camera_quantity = serializers.IntegerField()
    regions_facility_quantity = serializers.ListField()


class RegionSerializer(serializers.ModelSerializer):
    facility_quantity = serializers.IntegerField(read_only=True, default=0)
    camera_quantity = serializers.IntegerField(read_only=True, default=0)
    camera_vpn_quantity = serializers.IntegerField(read_only=True, default=0)
    class Meta:
        model = Region
        fields = ("id", "name", "shaffof_region_id", "region_choices",
                  "facility_quantity", "camera_quantity", "camera_vpn_quantity")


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


class FacilitySupervisorSerializer(serializers.ModelSerializer):
    class Meta:
        model = FacilitySupervisors
        fields = (
            "id",
            "facility",
            "fish",
            "phone_number",
            "organization_name",
            "identification_number",
            "role",
            "shaffof_id",
        )


class FacilityShaffofCreateSerializer(serializers.ModelSerializer):
    inspector = serializers.SlugRelatedField(
        slug_field="user_additional_informations__shaffof_id",
        queryset=User.objects.all(),
        required=False,
        allow_null=True,
    )
    region = serializers.SlugRelatedField(
        slug_field="shaffof_region_id", queryset=Region.objects.all(), required=False
    )
    city = serializers.SlugRelatedField(
        slug_field="shaffof_city_id", queryset=City.objects.all(), required=False
    )

    class Meta:
        model = Facility
        fields = (
            "id",
            "facility_application_type",
            "shaffof_id",
            "task_id",
            "name",
            "object_name",
            "region",
            "inspector",
            "deadline",
            "city",
            "payment_deadline",
            "cadastral_number",
            "construction_works",
            "location_building",
            "number_protocol",
            "reestr_number",
            "total_price",
            "price_supervision_service",
            "lat",
            "long",
            "stir",
            "phone",
            "cost",
            "rekvizit",
            "inspector_comment",
            "object_type",
            "difficulty_category",
            "funding_source",
            "sphere",
            "statistics",
            "application_status",
            "status",
            "customer",
        )


class FacilityBlockSerializer(serializers.ModelSerializer):

    class Meta:
        model = FacilityBlocks
        fields = (
            "id",
            "facility",
            "shaffof_block_id",
            "name",
            "type",
            "floor",
            "construction_area",
            "height",
            "length",
            "end_date",
        )


class FacilityShaffofUpdateSerializer(serializers.ModelSerializer):
    inspector = serializers.SlugRelatedField(
        slug_field="user_additional_informations__shaffof_id",
        queryset=User.objects.all(),
        required=False,
        allow_null=True,
    )
    region = serializers.SlugRelatedField(
        slug_field="shaffof_region_id", queryset=Region.objects.all(), required=False
    )
    city = serializers.SlugRelatedField(
        slug_field="shaffof_city_id", queryset=City.objects.all(), required=False
    )

    class Meta:
        model = Facility
        fields = (
            "id",
            "task_id",
            "name",
            "inspector",
            "deadline",
            "payment_deadline",
            "cadastral_number",
            "construction_works",
            "location_building",
            "number_protocol",
            "reestr_number",
            "total_price",
            "price_supervision_service",
            "lat",
            "long",
            "stir",
            "phone",
            "cost",
            "rekvizit",
            "inspector_comment",
            "object_type",
            "difficulty_category",
            "funding_source",
            "sphere",
            "statistics",
            "status",
            "application_status",
            "region",
            "city",
            "customer",
        )


class CustomerListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = ("id", "identification_number", "organization_name", "phone_number")


class FacilityShortSerializer(serializers.ModelSerializer):
    region = RegionSerializer(read_only=True)
    inspector = UserGetSerializer(read_only=True)
    supervisors = FacilitySupervisorSerializer(many=True, read_only=True)
    name = serializers.SerializerMethodField()
    customer = CustomerListSerializer()
    cameras_count = serializers.IntegerField(read_only=True)
    city = CitySerializer()

    class Meta:
        model = Facility
        fields = (
            "id",
            "shaffof_id",
            "task_id",
            "name",
            "object_name",
            "supervisors",
            "created_at",
            "region",
            "inspector",
            "deadline",
            "city",
            "location_building",
            "status",
            "funding_source",
            "cameras_count",
            "customer",
            "is_shaffof",
        )

    def get_name(self, obj):
        return obj.name or obj.object_name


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
            self.instance.is_viewed = True
            self.instance.save()
            return attrs
        elif attrs.get("comment") and (
            self.instance.ended_at + timedelta(minutes=30) < datetime.now()
        ):
            raise ConclutionCommentWriteTimeException()

        self.instance.is_viewed = True
        self.instance.save()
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
    lat = serializers.CharField()
    long = serializers.CharField()
    has_camera = serializers.BooleanField()


class FacilityCreateUpdateSerializer(FacilityShortSerializer):
    city = serializers.PrimaryKeyRelatedField(queryset=City.objects.all())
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


class OrganizationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Organization
        fields = ("id", "name", "type", "inn", "director_full_name", "address")


class OrganizationCreateUpdateSerializer(OrganizationSerializer):
    class Meta(OrganizationSerializer.Meta):
        fields = OrganizationSerializer.Meta.fields + ("facility",)
        read_only_fields = ("facility",)


class FacilityDetailSerializer(FacilityShortSerializer):
    cameras = serializers.SerializerMethodField()
    cameras_vpn_facility = serializers.SerializerMethodField()
    blocks = FacilityBlockSerializer(many=True, read_only=True)
    city = CitySerializer()
    customer = CustomerListSerializer()

    class Meta(FacilityShortSerializer.Meta):
        fields = FacilityShortSerializer.Meta.fields + (
            "city",
            "payment_deadline",
            "cadastral_number",
            "construction_works",
            "location_building",
            "number_protocol",
            "reestr_number",
            "total_price",
            "price_supervision_service",
            "lat",
            "long",
            "stir",
            "phone",
            "cost",
            "rekvizit",
            "inspector_comment",
            "object_type",
            "difficulty_category",
            "funding_source",
            "sphere",
            "statistics",
            "blocks",
            "cameras",
            "customer",
            "cameras_vpn_facility",
        )

    def get_cameras(self, obj):
        active_cameras = obj.cameras.filter(is_active=True)
        return CameraResponseSerializer(
            active_cameras, many=True, context=self.context
        ).data

    def get_cameras_vpn_facility(self, obj):
        active_cameras_vpn = obj.cameras_vpn_facility.filter(is_active=True)
        return CameraVPNDetailSerializer(
            active_cameras_vpn, many=True, context=self.context
        ).data


class SyncCreateUpdateSerializer(serializers.Serializer):
    shaffof_id = serializers.CharField(required=True)


class ApplicationListSerializer(serializers.ModelSerializer):
    inspector = UserGetSerializer(read_only=True)
    region = RegionSerializer(read_only=True)
    supervisors = FacilitySupervisorSerializer(many=True, read_only=True)
    name = serializers.SerializerMethodField()

    class Meta:
        model = Facility
        fields = (
            "id",
            "shaffof_id",
            "task_id",
            "supervisors",
            "name",
            "object_name",
            "inspector",
            "region",
            "created_at",
            "deadline",
            "application_status",
        )

    def get_name(self, obj):
        return obj.name or obj.object_name


class ApplicationDetailSerializer(ApplicationListSerializer):
    blocks = FacilityBlockSerializer(many=True, read_only=True)

    class Meta(ApplicationListSerializer.Meta):
        fields = ApplicationListSerializer.Meta.fields + (
            "city",
            "payment_deadline",
            "cadastral_number",
            "construction_works",
            "location_building",
            "number_protocol",
            "reestr_number",
            "total_price",
            "price_supervision_service",
            "lat",
            "long",
            "stir",
            "phone",
            "cost",
            "rekvizit",
            "inspector_comment",
            "object_type",
            "difficulty_category",
            "funding_source",
            "sphere",
            "statistics",
            "supervisors",
            "blocks",
            "cameras",
        )


class ConclutionInspectorCountSerializer(serializers.Serializer):
    inspector_pk = serializers.IntegerField()
    full_name = serializers.CharField()
    phone_number = serializers.CharField()
    region = serializers.CharField()
    count = serializers.IntegerField()


class ApplicationNewStatusCountListSerializer(serializers.Serializer):
    registration = serializers.IntegerField()
    re_registration = serializers.IntegerField()
    commissioning = serializers.IntegerField()


class ApplicationRegionCountListSerializer(serializers.Serializer):
    region = serializers.CharField()
    count = serializers.IntegerField()


class ReportApplicationViolationExeclSerializer(serializers.Serializer):
    file = serializers.FileField()


class ConclutionInspectorExcelSerializer(serializers.Serializer):
    file = serializers.FileField()


class ApplicationCalendarDetailSerializer(serializers.ModelSerializer):

    start_time = serializers.SerializerMethodField()
    name = serializers.SerializerMethodField()

    class Meta:
        model = Facility
        fields = (
            "id",
            "name",
            "facility_application_type",
            "application_status",
            "created_at",
            "start_time",
        )

    def get_start_time(self, obj):
        if obj.created_at:
            return obj.created_at.time().isoformat()
        return None

    def get_name(self, obj):
        return obj.name or obj.object_name


class ApplicationCalendarListSerializer(serializers.ModelSerializer):
    registration = serializers.IntegerField()
    re_registration = serializers.IntegerField()
    commissioning = serializers.IntegerField()
    application = ApplicationCalendarDetailSerializer(source="*", read_only=True)

    class Meta:
        model = Facility
        fields = ("registration", "re_registration", "commissioning", "application")


class ConclutionExcelSerializer(serializers.Serializer):
    file = serializers.FileField()


class CommissioningApplicationListSerializer(serializers.ModelSerializer):
    region = RegionSerializer()

    class Meta:
        model = CommissioningApplication
        fields = (
            "id",
            "task_id",
            "status",
            "end_date",
            "region",
            "customer",
        )


class CommissioningApplicationDetailSerializer(serializers.ModelSerializer):
    region = RegionSerializer()
    city = CitySerializer()

    class Meta:
        model = CommissioningApplication
        fields = (
            "id",
            "status",
            "shaffof_id",
            "task_id",
            "region",
            "city",
            "customer",
            "customer_inn",
            "property_owner",
            "propertry_tin",
            "building_cadastral",
            "building_address",
            "building_name",
            "building_type_name",
            "ownership_document",
            "end_date",
        )


class CommissioningApplicationSyncSerializer(serializers.ModelSerializer):
    region = serializers.DictField(write_only=True, required=False, allow_null=True)
    city = serializers.DictField(write_only=True, required=False, allow_null=True)

    class Meta:
        model = CommissioningApplication
        fields = [
            "task_id",
            "shaffof_id",
            "region",
            "city",
            "status",
            "customer",
            "customer_inn",
            "property_owner",
            "propertry_tin",
            "building_cadastral",
            "building_address",
            "building_name",
            "building_type_name",
            "ownership_document",
            "end_date",
        ]

    def validate_region(self, region_data):
        if isinstance(region_data, dict) and region_data.get("id"):
            region = Region.objects.filter(
                shaffof_region_id=region_data.get("id")
            ).first()
            if region:
                return region
        return None

    def validate_city(self, city_data):
        if isinstance(city_data, dict) and city_data.get("id"):
            city = City.objects.filter(shaffof_city_id=city_data.get("id")).first()
            if city:
                return city
        return None

    def _parse_date(self, dt):
        if not dt:
            return None
        try:
            return datetime.fromisoformat(dt.replace("Z", "+00:00"))
        except Exception:
            return None

    def validate_end_date(self, dt):
        return self._parse_date(dt)


class CommissioningApplicationBlockSerializer(serializers.ModelSerializer):

    class Meta:
        model = FacilityBlocks
        fields = (
            "id",
            "commissioning_application",
            "shaffof_block_id",
            "name",
            "type",
            "floor",
            "construction_area",
            "height",
            "length",
            "end_date",
        )


class FacilityCustomCreateUpdateSerializer(serializers.ModelSerializer):
    is_shaffof = serializers.BooleanField(
        read_only=True,
    )

    class Meta:
        model = Facility
        fields = (
            "id",
            "name",
            "inspector",
            "region",
            "city",
            "task_id",
            "customer",
            "status",
            "is_shaffof",
        )

    def create(self, validated_data):
        validated_data["is_shaffof"] = False
        return super().create(validated_data)

    def update(self, instance, validated_data):
        is_shaffof = instance.is_shaffof
        if is_shaffof:
            raise ValidationError(
                message="Facility that is from shaffof can not be updated"
            )
        if instance.status in [
            Facility.FacilityStatusType.FINISHED,
            Facility.FacilityStatusType.CANCELLED,
        ]:
            raise ValidationError(
                message="Cannot update facility with finished or cancelled status."
            )
        return super().update(instance, validated_data)


class ConclutionReportPageSerializer(serializers.Serializer):
    name = serializers.CharField()
    region_choices = serializers.CharField()
    total = serializers.IntegerField()


class ApplicationStatusSerializer(serializers.Serializer):
    # type
    name = serializers.CharField(required=False)
    region_choices = serializers.CharField(required=False)
    registration = serializers.IntegerField(required=False)
    re_registration = serializers.IntegerField(required=False)
    commissioning = serializers.IntegerField(required=False)

    # status
    new = serializers.IntegerField(required=False)
    inspector = serializers.IntegerField(required=False)
    register = serializers.IntegerField(required=False)
    accepted = serializers.IntegerField(required=False)
    rejected = serializers.IntegerField(required=False)
    cancelled = serializers.IntegerField(required=False)
    inspector_director = serializers.IntegerField(required=False)

    # commissioning
    assign_object = serializers.IntegerField(required=False)
    sent_to_organizations = serializers.IntegerField(required=False)
    at_inspector = serializers.IntegerField(required=False)
    boss_reviewing = serializers.IntegerField(required=False)
    permit_issued = serializers.IntegerField(required=False)
    sent_to_department = serializers.IntegerField(required=False)
    inspection_rejected = serializers.IntegerField(required=False)
    organization_rejected = serializers.IntegerField(required=False)
    canceled = serializers.IntegerField(required=False)
    at_operator = serializers.IntegerField(required=False)
    total = serializers.IntegerField(required=False)


class FacilityStatusSerializer(serializers.Serializer):
    facility_id = serializers.IntegerField(required=False)
    name = serializers.CharField(required=False)
    facility = serializers.CharField(required=False)
    facility_count = serializers.IntegerField(required=False)
    region_choices = serializers.CharField(required=False)
    violation = serializers.IntegerField(required=False)
    ai_violation = serializers.IntegerField(required=False)
    camera = serializers.IntegerField(required=False)


class FacilityCameraVPNStreamSerializer(serializers.Serializer):
    streams = serializers.ListField()
