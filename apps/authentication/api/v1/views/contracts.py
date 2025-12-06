from drf_yasg import openapi

from apps.authentication.api.v1.controllers.contracts import (
    EmploymentContractListController,
    EmploymentContractUpdateDetailsController,
    UniversalDocumentCreateListController,
    UniversalDocumentUpdateDetailsController,
)
from apps.authentication.models import UniversalDocument, EmploymentContract
from apps.core.core import APIView, APIViewObject
from apps.core.permissions import IsHrPermission, IsOperatorPermission
from apps.core.swagger import auto_schema


class EmploymentContractListAPIView(APIView):
    permission_classes = [IsHrPermission | IsOperatorPermission]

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
            openapi.Parameter(
                "user",
                openapi.IN_QUERY,
                description="Filter by user id",
                type=openapi.TYPE_INTEGER,
            ),
        ],
    )
    def get(self, request, *args, **kwargs):
        return EmploymentContractListController(request=request).execute()


class EmploymentContractUpdateDetailsAPIView(APIViewObject):
    permission_classes = [IsHrPermission | IsOperatorPermission]
    model = EmploymentContract
    lookup_field = "id"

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


class UniversalDocumentCreateListAPIView(APIView):
    permission_classes = [IsHrPermission | IsOperatorPermission]

    @auto_schema(
        controller_map={200: UniversalDocumentCreateListController},
        tags=["Universal Document"],
        description="Universal Document Create API",
    )
    def post(self, request, *args, **kwargs):
        return UniversalDocumentCreateListController(request=request).execute()

    @auto_schema(
        controller_map={200: UniversalDocumentCreateListController},
        tags=["Universal Document"],
        description="Universal Document list API",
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
                "doc_type",
                openapi.IN_QUERY,
                description="Filter by contract contract type "
                "(reference, unpaid_leave, vacation, business_trip)",
                type=openapi.TYPE_STRING,
            ),
        ],
    )
    def get(self, request, *args, **kwargs):
        return UniversalDocumentCreateListController(request=request).execute()


class UniversalDocumentUpdateDetailsAPIView(APIViewObject):
    permission_classes = [IsHrPermission | IsOperatorPermission]
    model = UniversalDocument
    lookup_field = "id"

    @auto_schema(
        controller_map={200: UniversalDocumentUpdateDetailsController},
        tags=["Universal Document"],
        description="Universal Document Update API",
    )
    def patch(self, request, *args, **kwargs):
        return UniversalDocumentUpdateDetailsController(
            request=request, universal_document_obj=self.get_object()
        ).execute()

    @auto_schema(
        controller_map={200: UniversalDocumentUpdateDetailsController},
        tags=["Universal Document"],
        description="Universal Document details API",
    )
    def get(self, request, *args, **kwargs):
        return UniversalDocumentUpdateDetailsController(
            request=request, universal_document_obj=self.get_object()
        ).execute()
