from rest_framework import serializers

from apps.device.models import Tablet, TabletData
from apps.authentication.models import User


class TabletListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tablet
        fields = ("id", "name", "inspector", "device_no", "given_at", "tablet_type")


class TabletCreateUpdateSerializer(serializers.Serializer):
    inspector = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.filter(role=User.UserRoles.INSPECTOR)
    )
    name = serializers.CharField()
    device_no = serializers.CharField()
    tablet_type = serializers.ChoiceField(
        choices=Tablet.TabletType.choices, default=Tablet.TabletType.SAMSUNG
    )
    given_at = serializers.DateField()


class TabletDataListCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = TabletData
        fields = (
            "id",
            "device_id",
            "long",
            "lat",
            "battery_percentage",
            "connection_status",
        )
