from rest_framework import serializers
from apps.core.exceptions import ValidationError
from apps.authentication.models import User, UserAdditionalInformation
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


class UserGetSerializer(serializers.ModelSerializer):
    inspector_body_cam = BodyCameraListSerializer(read_only=True)
    inspector_tablet = TabletListSerializer(read_only=True)
    additional_info = UserAdditionalInformationSerializer(read_only=True)
    region_name = serializers.SerializerMethodField()
    city_name = serializers.SerializerMethodField()
    region_choices = serializers.CharField(
        source="region.region_choices", read_only=True, allow_null=True
    )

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
        )

    def get_region_name(self, obj):
        return getattr(obj.region, "name", "")

    def get_city_name(self, obj):
        return getattr(obj.city, "name", "")


class UserSelfUpdateSerializer(UserSerializerCreateUpdate):
    class Meta(UserSerializerCreateUpdate.Meta):
        read_only_fields = ("role",)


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


class InspectorsSyncSerializer(serializers.Serializer):
    username = serializers.CharField(required=True)
    full_name = serializers.CharField(required=True)
    phone_number = serializers.CharField(required=False, allow_blank=True)
    pinfl = serializers.CharField(required=False, allow_blank=True)
    shaffof_id = serializers.IntegerField(required=True)
    organization_name = serializers.CharField(required=False, allow_blank=True)

    region = serializers.PrimaryKeyRelatedField(
        queryset=Region.objects.all(), allow_null=True, required=False
    )

    def create(self, validated_data):
        user = User.objects.create(
            username=validated_data["username"],
            full_name=validated_data["full_name"],
            phone_number=validated_data.get("phone_number"),
            region=validated_data.get("region"),
            role="inspector",
        )
        user.password = validated_data["pinfl"]
        user.save()

        UserAdditionalInformation.objects.create(
            user=user,
            pinfl=validated_data["pinfl"],
            shaffof_id=validated_data["shaffof_id"],
            organization_name=validated_data.get("organization_name", ""),
        )
        return user

    def update(self, instance, validated_data):
        user = instance.user
        user.full_name = validated_data["full_name"]
        user.phone_number = validated_data.get("phone_number")
        user.region = validated_data.get("region")
        user.role = "inspector"
        user.save()

        instance.shaffof_id = validated_data["shaffof_id"]
        instance.organization_name = validated_data.get("organization_name", "")
        instance.save()

        return instance
