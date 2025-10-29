from rest_framework import serializers
from apps.authentication.models import EmploymentContract, UniversalDocument
from apps.core.exceptions import ValidationError
from apps.authentication.api.v1.serializers.user import UserShortSerializer


class EmploymentContractSerializer(serializers.ModelSerializer):
    class Meta:
        model = EmploymentContract
        fields = (
            "id",
            "user",
            "start_date",
            "end_date",
            "start_date_work",
            "order_number",
            "order_date",
            "is_end_time",
            "contract_type",
            "rate",
            "file",
        )

    def validate(self, attrs):
        start_date = attrs.get("start_date")
        end_date = attrs.get("end_date")
        is_end_time = attrs.get("is_end_time", True)

        if not is_end_time and not end_date:
            raise ValidationError(
                message="End date is required for contracts with a fixed term.",
                message_key="end_date_required",
            )
        if start_date and end_date and end_date < start_date:
            raise ValidationError(
                message="End date cannot be earlier than the start date.",
                message_key="end_date_small",
            )

        return attrs


class EmploymentContractDetailSerializer(EmploymentContractSerializer):
    user = UserShortSerializer(read_only=True)

    class Meta(EmploymentContractSerializer.Meta):
        fields = EmploymentContractSerializer.Meta.fields + ("user",)


class EmploymentContractShortSerializer(serializers.ModelSerializer):
    user = UserShortSerializer(read_only=True)

    class Meta:
        model = EmploymentContract
        fields = (
            "id",
            "user",
            "start_date",
            "end_date",
            "start_date_work",
            "order_number",
            "contract_type",
            "rate",
            "file",
        )


class UniversalDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = UniversalDocument
        fields = ("id", "user", "start_date", "end_date", "reason", "file", "doc_type")


class UniversalDocumentDetailSerializer(UniversalDocumentSerializer):
    user = UserShortSerializer(read_only=True)

    class Meta(UniversalDocumentSerializer.Meta):
        fields = UniversalDocumentSerializer.Meta.fields + ("user",)


class UniversalDocumentShortSerializer(serializers.ModelSerializer):
    user = UserShortSerializer(read_only=True)

    class Meta:
        model = UniversalDocument
        fields = ("id", "user", "start_date", "end_date", "doc_type", "file")
