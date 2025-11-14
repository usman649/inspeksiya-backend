from rest_framework.views import APIView

from apps.core.permissions import IsOperatorPermission
from apps.core.swagger import auto_schema
from apps.violation.models import OperatorViolation
from apps.violation.api.v1.controllers.operator_violation import (
    OperatorViolationListController,
    OperatorViolationCreateController,
)


class OperatorViolationListAPIView(APIView):
    permission_classes = [IsOperatorPermission]
    model = OperatorViolation

    @auto_schema(
        controller_map={200: OperatorViolationListController},
        tags=["Operator-violations"],
        operation_description="Operator violation list",
    )
    def get(self, request, *args, **kwargs):
        return OperatorViolationListController(request=request).execute()


class OperatorViolationCreateAPIView(APIView):
    permission_classes = [IsOperatorPermission]
    model = OperatorViolation

    @auto_schema(
        controller_map={200: OperatorViolationCreateController},
        tags=["Operator-violations"],
        operation_description="Operator violation create",
    )
    def post(self, request, *args, **kwargs):
        return OperatorViolationCreateController(request=request).execute()
