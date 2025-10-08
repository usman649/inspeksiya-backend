from rest_framework import serializers

from apps.core.models import Event


class EventCreatUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Event
        fields = ("id", "title", "description", "date", "start_time", "owner")
        read_only_fields = ("owner",)
