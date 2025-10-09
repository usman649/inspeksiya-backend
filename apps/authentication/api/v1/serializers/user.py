from rest_framework import serializers
from apps.core.exceptions import ValidationError
from apps.authentication.models import User


class InspectorQuantitySerializer(serializers.Serializer):
    inspektor_quantity = serializers.IntegerField()


class UserSerializerCreateUpdate(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "password",
            "full_name",
            "role",
            "phone_number",
            "is_active",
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


class UserGetSerializer(serializers.ModelSerializer):
    body_camera_id = serializers.IntegerField(source="inspector_body_cam.device_no")

    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "full_name",
            "role",
            "phone_number",
            "body_camera_id",
            "is_active",
        )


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


class TokenSerializer(serializers.Serializer):
    access_token = serializers.CharField()
    refresh_token = serializers.CharField()
