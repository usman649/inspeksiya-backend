from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from apps.core.swagger import auto_schema

from apps.violation.api.v1.controllers.violation import ViolationCreateListController


class ViolationCreateListAPIView(APIView):
    permission_classes = [IsAuthenticated]

    @auto_schema(
        controller_map={201: ViolationCreateListController},
        tags=["Violation"],
        operation_description="Create violation",
    )
    def post(self, request, *args, **kwargs):
        return ViolationCreateListController(request=request).execute()

    @auto_schema(
        controller_map={200: ViolationCreateListController},
        tags=["Violation"],
        operation_description="List of violations",
    )
    def get(self, request, *args, **kwargs):
        return ViolationCreateListController(request=request).execute()
