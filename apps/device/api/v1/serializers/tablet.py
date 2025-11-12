from rest_framework import serializers

from apps.device.models import Tablet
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
    device_no = serializers.IntegerField()
    tablet_type = serializers.ChoiceField(
        choices=Tablet.TabletType.choices, default=Tablet.TabletType.SAMSUNG
    )
    given_at = serializers.DateField()
