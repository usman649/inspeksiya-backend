from rest_framework import status
from apps.core.controllers import BaseCRUDController, BaseController
from apps.violation.api.v1.serializers.violation import (
    ViolationCreateSerializer,
    ViolationListSerializer,
    ViolationStatisticsSerializer,
)
from apps.violation.models import Violation
from django.utils import timezone
from datetime import timedelta


class ViolationStatisticsController(BaseController):
    response_serializer_class = ViolationStatisticsSerializer

    def _execute(self, *args, **kwargs):
        violations_quantity = Violation.objects.filter(
            created_at__gte=timezone.now() - timedelta(days=30)
        ).count()
        return self.get_response_object(
            obj={"violations_quantity": violations_quantity},
            context={"request": self.request},
        )


class ViolationCreateListController(BaseCRUDController):
    response_serializer_class = ViolationListSerializer
    serializer_class = ViolationCreateSerializer

    def get(self, *args, **kwargs):
        violations = Violation.objects.all()
        return self.get_paginated_response(
            violations, context={"request": self.request}
        )

    def post(self, *args, **kwargs):
        serializer = self.serializer_class(data=self.request.data)
        serializer.is_valid(raise_exception=True)
        violation = serializer.save()
        return self.get_response_object(
            violation,
            context={"request": self.request},
            status_code=status.HTTP_201_CREATED,
        )
