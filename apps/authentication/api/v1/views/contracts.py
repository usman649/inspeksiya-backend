from drf_yasg import openapi

from apps.authentication.api.v1.controllers.contracts import (
    EmploymentContractListController,
    EmploymentContractUpdateDetailsController,
)
from apps.core.core import APIView, APIViewObject
from apps.core.permissions import IsHrPermission
from apps.core.swagger import auto_schema


class EmploymentContractListAPIView(APIView):
    permission_classes = [IsHrPermission]

    @auto_schema(
        controller_map={201: EmploymentContractListController},
        tags=["Employment Contract"],
        description="Employment Contract API",
    )
    def post(self, request, *args, **kwargs):
        return EmploymentContractListController(request=request).execute()

    @auto_schema(
        controller_map={200: EmploymentContractListController},
        tags=["Employment Contract"],
        description="Employment Contract list",
        manual_parameters=[
            openapi.Parameter(
                "search",
                openapi.IN_QUERY,
                description="Search by user full name or order number",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                "start_date",
                openapi.IN_QUERY,
                description="Filter by start date (YYYY-MM-DD)",
                type=openapi.TYPE_STRING,
                format="date",
            ),
            openapi.Parameter(
                "end_date",
                openapi.IN_QUERY,
                description="Filter by end date (YYYY-MM-DD)",
                type=openapi.TYPE_STRING,
                format="date",
            ),
            openapi.Parameter(
                "is_end_time",
                openapi.IN_QUERY,
                description="Filter by contract type "
                "(True - limited, False - unlimited) ",
                type=openapi.TYPE_BOOLEAN,
            ),
            openapi.Parameter(
                "rate",
                openapi.IN_QUERY,
                description="Filter by contract rate",
                type=openapi.FORMAT_FLOAT,
            ),
            openapi.Parameter(
                "contract_type",
                openapi.IN_QUERY,
                description="Filter by contract contract type (main, substitute)",
                type=openapi.TYPE_STRING,
            ),
        ],
    )
    def get(self, request, *args, **kwargs):
        return EmploymentContractListController(request=request).execute()


class EmploymentContractUpdateDetailsAPIView(APIViewObject):
    permission_classes = [IsHrPermission]

    @auto_schema(
        controller_map={200: EmploymentContractUpdateDetailsController},
        tags=["Employment Contract"],
        description="Employment Contract update",
    )
    def patch(self, request, *args, **kwargs):
        return EmploymentContractUpdateDetailsController(
            request=request, contract_obj=self.get_object()
        ).execute()

    @auto_schema(
        controller_map={200: EmploymentContractUpdateDetailsController},
        tags=["Employment Contract"],
        description="Employment Contract details",
    )
    def get(self, request, *args, **kwargs):
        return EmploymentContractUpdateDetailsController(
            request=request, contract_obj=self.get_object()
        ).execute()
