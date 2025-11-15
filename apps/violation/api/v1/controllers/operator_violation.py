from apps.core.controllers import BaseController
from apps.authentication.models import User
from apps.violation.models import OperatorViolation
from apps.violation.api.v1.serializers.operator_violation import (
    OperatorViolationListSerializer,
    OperatorViolationCreateSerializer,
)
from apps.violation.api.v1.filters.operator_violation_filter import (
    OperatorViolationFilter,
)

from rest_framework import status


class OperatorViolationListController(BaseController):
    response_serializer_class = OperatorViolationListSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role in [
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.SUPERADMIN,
        ]:
            return OperatorViolation.objects.select_related(
                "inspector",
                "facility",
            )
        return OperatorViolation.objects.filter(
            facility__region=user.region
        ).select_related(
            "inspector",
            "facility",
        )

    def _execute(self, *args, **kwargs):
        operator_violations = OperatorViolationFilter(
            self.request.query_params, queryset=self.get_queryset()
        ).qs
        return self.get_paginated_response(
            operator_violations, context={"request": self.request}
        )


class OperatorViolationCreateController(BaseController):
    serializer_class = OperatorViolationCreateSerializer

    def _execute(self, *args, **kwargs):
        serializer = self.serializer_class(data=self.request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return self.get_response_object(
            context={"request": self.request},
            status_code=status.HTTP_201_CREATED,
        )
