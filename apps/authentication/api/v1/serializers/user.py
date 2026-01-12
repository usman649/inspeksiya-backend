from rest_framework import serializers

from apps.core.exceptions import ValidationError
from apps.authentication.models import (
    User,
    UserAdditionalInformation,
)
from apps.device.api.v1.serializers.tablet import TabletListSerializer
from apps.object.models import Region, City
from apps.device.api.v1.serializers.device import BodyCameraListSerializer


class UserAdditionalInformationSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserAdditionalInformation
        fields = ("id", "user", "shaffof_id", "organization_name", "pinfl")

        read_only_field = ("user",)


class InspectorQuantitySerializer(serializers.Serializer):
    inspektor_quantity = serializers.IntegerField()


class UserSerializerCreateUpdate(serializers.ModelSerializer):
    additional_info = UserAdditionalInformationSerializer(required=False)
    region = serializers.SlugRelatedField(
        slug_field="shaffof_region_id", queryset=Region.objects.all()
    )
    city = serializers.SlugRelatedField(
        slug_field="shaffof_city_id", queryset=City.objects.all()
    )

    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "password",
            "full_name",
            "role",
            "phone_number",
            "region",
            "city",
            "is_active",
            "additional_info",
        )
        write_only_fields = ("password",)

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance

    def validate_role(self, value):
        request = self.context.get("request")
        user = getattr(request, "user", None)
        if user and user.get_role() != User.UserRoles.SUPERADMIN:
            if value == User.UserRoles.SUPERADMIN:
                raise ValidationError(
                    message="Only superadministrators can assign SUPERADMIN role.",
                    message_key="permission_denied",
                )
        return value

    def validate(self, attrs):
        city = attrs.get("city")
        region = attrs.get("region")

        if city and region:
            if city.region_id != region.id:
                raise ValidationError(
                    message="The selected city does not belong to the current region.",
                    message_key="city_region_mismatch",
                )

        elif city and not region and hasattr(self, "instance") and self.instance:
            existing_region = self.instance.region
            if existing_region and city.region_id != existing_region.id:
                raise ValidationError(
                    message="The selected city does not belong to the current region.",
                    message_key="city_region_mismatch",
                )

        return attrs


class UserSerializerCreateUpdateWithoutShaffof(serializers.ModelSerializer):
    additional_info = UserAdditionalInformationSerializer(required=False)
    region_choices = serializers.CharField(
        source="region.region_choices", read_only=True, allow_null=True
    )

    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "password",
            "full_name",
            "role",
            "phone_number",
            "region",
            "region_choices",
            "city",
            "is_active",
            "additional_info",
        )
        write_only_fields = (
            "password",
        )

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance

    def validate_role(self, value):
        request = self.context.get("request")
        user = getattr(request, "user", None)
        if user and user.get_role() != User.UserRoles.SUPERADMIN:
            if value == User.UserRoles.SUPERADMIN:
                raise ValidationError(
                    message="Only superadministrators can assign SUPERADMIN role.",
                    message_key="permission_denied",
                )
        return value

    def validate(self, attrs):
        city = attrs.get("city")
        region = attrs.get("region")

        if city and region:
            if city.region_id != region.id:
                raise ValidationError(
                    message="The selected city does not belong to the current region.",
                    message_key="city_region_mismatch",
                )

        elif city and not region and hasattr(self, "instance") and self.instance:
            existing_region = self.instance.region
            if existing_region and city.region_id != existing_region.id:
                raise ValidationError(
                    message="The selected city does not belong to the current region.",
                    message_key="city_region_mismatch",
                )

        return attrs


class UserGetSerializer(serializers.ModelSerializer):
    inspector_body_cam = BodyCameraListSerializer(read_only=True)
    inspector_tablet = TabletListSerializer(read_only=True)
    additional_info = UserAdditionalInformationSerializer(read_only=True)
    region_name = serializers.SerializerMethodField()
    city_name = serializers.SerializerMethodField()
    region_choices = serializers.CharField(
        source="region.region_choices", read_only=True, allow_null=True
    )
    is_contracted = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "full_name",
            "role",
            "phone_number",
            "inspector_body_cam",
            "region_name",
            "city_name",
            "region",
            "region_choices",
            "city",
            "is_active",
            "additional_info",
            "inspector_tablet",
            "is_contracted",
        )

    def get_region_name(self, obj):
        return getattr(obj.region, "name", "")

    def get_city_name(self, obj):
        return getattr(obj.city, "name", "")

    def get_is_contracted(self, obj):
        return obj.user_contracts.exists()


class MeSerializer(serializers.ModelSerializer):
    old_password = serializers.CharField(
        write_only=True,
        required=False,
        allow_blank=True,
    )
    password = serializers.CharField(
        write_only=True,
        required=False,
        allow_blank=True,
    )

    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "old_password",
            "password",
            "full_name",
            "phone_number",

        )
        write_only_fields = ("password", "old_password")

    def update(self, instance, validated_data):
        old_password = validated_data.pop("old_password", None)
        new_password = validated_data.pop("password", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if new_password is not None:
            if not old_password:
                raise serializers.ValidationError(
                    {"old_password": "Old password is required."}
                )

            if not instance.check_password(old_password):
                raise serializers.ValidationError(
                    {"old_password": "Old password is incorrect."}
                )

            instance.set_password(new_password)

        instance.save()
        return instance


class UserSelfUpdateSerializer(MeSerializer):
    class Meta(MeSerializer.Meta):
        read_only_fields = ("role",)

    def update(self, instance, validated_data):
        if "username" in validated_data:
            validated_data["username"] = validated_data["username"].lower().strip()
        return super().update(instance, validated_data)


class UserLoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()

    def validate(self, attrs):
        user = User.objects.authenticate(
            username=attrs["username"], password=attrs["password"]
        )
        if not user:
            raise ValidationError(
                message="Invalid username or password",
                message_key="invalid_username_or_password",
            )
        attrs["user"] = user
        return attrs


class UserShortSerializer(serializers.ModelSerializer):
    region_name = serializers.SerializerMethodField()
    city_name = serializers.SerializerMethodField()
    region_choices = serializers.CharField(
        source="region.region_choices", read_only=True, allow_null=True
    )

    class Meta:
        model = User
        fields = (
            "id",
            "full_name",
            "role",
            "phone_number",
            "region_name",
            "city_name",
            "region",
            "region_choices",
            "city",
        )

    def get_region_name(self, obj):
        return getattr(obj.region, "name", "")

    def get_city_name(self, obj):
        return getattr(obj.city, "name", "")


class TokenSerializer(serializers.Serializer):
    access_token = serializers.CharField()
    refresh_token = serializers.CharField()


class InspectorSyncSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField(required=False, allow_blank=True)
    surname = serializers.CharField(required=False, allow_blank=True)
    middle_name = serializers.CharField(required=False, allow_blank=True)
    login = serializers.CharField(required=False, allow_blank=True)
    pinfl = serializers.CharField(max_length=14, required=False, allow_blank=True)
    phone = serializers.CharField(required=False, allow_blank=True, max_length=14)
    organization_name = serializers.CharField(required=False, allow_blank=True)
    region = serializers.DictField(required=False)

    def validate_pinfl(self, value):
        return (value or "").strip()[:14]

    def validate_phone(self, value):
        return (value or "")[:14]

    def validate_region(self, value):
        if not value or not isinstance(value, dict) or not value.get("id"):
            raise serializers.ValidationError("Region required")

        region = Region.objects.filter(shaffof_region_id=value["id"]).first()
        if not region:
            raise serializers.ValidationError("Region not found")
        return region

    def create(self, validated_data):
        full_name = " ".join(
            filter(
                None,
                [
                    validated_data.get("name", ""),
                    validated_data.get("surname", ""),
                    validated_data.get("middle_name", ""),
                ],
            )
        ).strip()

        user = User.objects.create(
            username=f"{validated_data.get('login', full_name)}_"
                     f"{validated_data.get('pinfl', '')}",
            full_name=full_name,
            phone_number=validated_data.get("phone", ""),
            region=validated_data.get("region", None),
            role=User.UserRoles.INSPECTOR,
            is_active=True,
        )
        user.set_password(validated_data.get("pinfl", full_name))
        user.save()

        return UserAdditionalInformation.objects.create(
            user=user,
            shaffof_id=validated_data.get("id", 1),
            organization_name=validated_data.get("organization_name", "Kiritilmagan"),
            pinfl=validated_data.get("pinfl", ""),
        )

    def update(self, instance, validated_data):
        full_name = " ".join(
            filter(
                None,
                [
                    validated_data.get("name", ""),
                    validated_data.get("surname", ""),
                    validated_data.get("middle_name", ""),
                ],
            )
        ).strip()

        user = instance.user
        user.full_name = full_name
        user.phone_number = validated_data.get("phone", "")
        user.region = validated_data["region"]
        user.role = User.UserRoles.INSPECTOR

        if not user.password or len(user.password) < 50:
            user.set_password(validated_data["pinfl"])
        user.save()

        instance.shaffof_id = validated_data["id"]
        instance.organization_name = validated_data.get("organization_name", "")
        instance.save()

        return instance


class UserRoleCountSerializer(serializers.Serializer):
    name = serializers.CharField(required=False)
    region_choices = serializers.CharField(required=False)

    super_admin = serializers.IntegerField(required=False)
    hr = serializers.IntegerField(required=False)
    republic_hr = serializers.IntegerField(required=False)
    operator = serializers.IntegerField(required=False)
    republic_operator = serializers.IntegerField(required=False)
    inspector = serializers.IntegerField(required=False)
    republic_inspector = serializers.IntegerField(required=False)
    complainant = serializers.IntegerField(required=False)
    republic_complainant = serializers.IntegerField(required=False)

    total = serializers.IntegerField(required=False)


class OperatorViolationsSerializer(serializers.Serializer):
    id = serializers.IntegerField(required=False)
    full_name = serializers.CharField(required=False)
    region_choices = serializers.CharField(required=False)
    region_name = serializers.CharField(required=False)
    name = serializers.CharField(required=False)
    ai_violation = serializers.IntegerField(required=False)
    operator_violation = serializers.IntegerField(required=False)


class InspectorFacilitySerializer(serializers.Serializer):
    id = serializers.IntegerField()
    full_name = serializers.CharField(required=False)
    region_choices = serializers.CharField(required=False)
    city_name = serializers.CharField(required=False)
    facility_count = serializers.IntegerField(required=False)
    conclusion_count = serializers.IntegerField(required=False)
