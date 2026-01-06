from apps.core.models import Log
from rest_framework import serializers



class LogSerializer(serializers.ModelSerializer):
    class Meta:
        model = Log
        fields = (
            "id",
            "user",
            "log_type",
            "method",
            "action",
            "integration_name",
            "payload",
            "created_at",
        )


