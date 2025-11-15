from apps.core.controllers import BaseController, BaseCRUDController
from apps.authentication.models import User
from apps.violation.models import OperatorViolation
from apps.violation.api.v1.serializers.operator_violation import (
    OperatorViolationListSerializer,
    OperatorViolationCreateSerializer,
    OperatorViolationUpdateSerializer,
)
from apps.violation.api.v1.filters.operator_violation_filter import (
    OperatorViolationFilter,
)

from rest_framework import status
from urllib.request import Request


class OperatorViolationListController(BaseController):
    response_serializer_class = OperatorViolationListSerializer

    def get_queryset(self):
        user = self.request.user
        is_archived = self.request.query_params.get("is_archived")
        if user.role in [
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.SUPERADMIN,
        ]:
            operator_violations = OperatorViolation.objects.select_related(
                "inspector",
                "facility",
            )
        else:
            operator_violations = OperatorViolation.objects.filter(
                facility__region=user.region
            ).select_related(
                "inspector",
                "facility",
            )

        if is_archived in ["True", "true", "1"]:
            return operator_violations.filter(
                operator_violation_status__in=[
                    OperatorViolation.OperatorViolationStatus.IN_PROCESS,
                    OperatorViolation.OperatorViolationStatus.CANCELED,
                    OperatorViolation.OperatorViolationStatus.RESOLVED,
                ]
            )
        return operator_violations.filter(
            operator_violation_status=OperatorViolation.OperatorViolationStatus.NEW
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


class OperatorViolationUpdateController(BaseCRUDController):
    response_serializer_class = OperatorViolationListSerializer
    serializer_class = OperatorViolationUpdateSerializer

    def __init__(self, request: Request, operator_violation_obj: OperatorViolation):
        super().__init__(request)
        self.operator_violation_obj = operator_violation_obj

    def _execute(self, *args, **kwargs):
        serializer = self.serializer_class(
            data=self.request.data,
            instance=self.operator_violation_obj,
            context={"request": self.request},
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        update_operator_violation = serializer.save()
        return self.get_response_object(
            update_operator_violation,
            status_code=status.HTTP_200_OK,
            context={"request": self.request},
        )
