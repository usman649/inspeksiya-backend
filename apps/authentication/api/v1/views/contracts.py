from apps.authentication.api.v1.controllers.contracts import (
    EmploymentContractController,
)
from apps.core.core import APIView
from apps.core.permissions import IsHrPermission
from apps.core.swagger import auto_schema


class EmploymentContractAPIView(APIView):
    permission_classes = [IsHrPermission]

    @auto_schema(
        controller_map={201: EmploymentContractController},
        tags=["Employment Contract"],
        description="Employment Contract API",
    )
    def post(self, request, *args, **kwargs):
        return EmploymentContractController(request=request).execute()

    @auto_schema(
        controller_map={200: EmploymentContractController},
        tags=["Employment Contract"],
        description="Employment Contract list",
    )
    def get(self, request, *args, **kwargs):
        return EmploymentContractController(request=request).execute()
