from rest_framework import status
from apps.core.controllers import BaseCRUDController
from apps.violation.api.v1.serializers.violation import (
    ViolationCreateSerializer,
    ViolationListSerializer,
)
from apps.violation.models import Violation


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
