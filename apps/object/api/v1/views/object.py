from rest_framework.views import APIView
from rest_framework.authentication import TokenAuthentication
from apps.core.swagger import auto_schema
from drf_yasg import openapi
from apps.core.core import APIViewObject
from apps.object.api.v1.controllers.object import (
    FacilityListController,
    FacilityCRUDController,
    OrganizationCreateController,
    OrganizationUpdateDeleteController,
    FacilityFileCreateController,
    FacilityFileUpdateDeleteController,
    ObjectsQuantityController,
    FacilitySyncCreateUpdateController,
    ApplicationSyncCreateUpdateController,
    ApplicationListController,
    ApplicationDetailController,
    ConclutionCreateListController,
    ConclutionDetailUpdateController,
    ConclutionShaffofFinishedController,
    ApplicationNewStatusCountListController,
    ConclutionInspectorCountListController,
    ApplicationRegionCountListController,
    ReportApplicationViolationExeclController,
    ConclutionInspectorCountExcelController,
    ApplicationCalendarListController,
    ConclutionExcelController,
    CommissioningApplicationListController,
    CommissioningApplicationDetailController,
    CustomerListController,
    FacilityCustomerCreateController,
    FacilityCustomUpdateDeleteController,
    ConclutionReportPageController,
    ConclutionExcelReportPageController,
    ApplicationResultController,
    ApplicationResultExcelController,
    FacilityRegionCountReportPageExcelController,
    FacilityRegionCountReportPageController,
    FacilityViolationsCountReportPageExcelController,
    FacilityViolationsCountReportPageController,
    FacilityCameraVPNStreamController,
)
from apps.object.api.v1.serializers.object import SyncCreateUpdateSerializer
from apps.object.models import (
    Facility,
    Organization,
    FacilityFile,
    CommissioningApplication,
    Customer,
)
from apps.core.permissions import (
    IsComplainantPermission,
    IsOperatorPermission,
    IsRepublicOperatorPermission,
)
from apps.object.models import Conclution


class ConclutionCreateShaffofAPIView(APIView):
    authentication_classes = [TokenAuthentication]

    @auto_schema(
        controller_map={201: ConclutionCreateListController},
        tags=["Shaffof Conclution"],
        operation_description="Conclutions create",
    )
    def post(self, request, *args, **kwargs):
        return ConclutionCreateListController(request=request).execute()


class ConclutionShaffofFinishedAPIView(APIView):
    authentication_classes = [TokenAuthentication]

    @auto_schema(
        controller_map={200: ConclutionShaffofFinishedController},
        tags=["Shaffof Conclution"],
        operation_description="Conclution inspector work finished",
    )
    def post(self, request, *args, **kwargs):
        return ConclutionShaffofFinishedController(request=request).execute()


class ConclutionListAPIView(APIView):
    permission_classes = [IsComplainantPermission | IsOperatorPermission]

    @auto_schema(
        controller_map={200: ConclutionCreateListController},
        tags=["Conclution"],
        operation_description="Conclutions list",
        manual_parameters=[
            openapi.Parameter(
                name="search",
                in_=openapi.IN_QUERY,
                description="Conclution search by "
                "inspector full name, compliance full name or facility name",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                name="inspector",
                in_=openapi.IN_QUERY,
                description="Conclution filter by inspector ID",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="compliance",
                in_=openapi.IN_QUERY,
                description="Conclution filter by compliance ID",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="facility",
                in_=openapi.IN_QUERY,
                description="Conclution filter by facility ID",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="region",
                in_=openapi.IN_QUERY,
                description="Conclution filter by region ID",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="start_date",
                in_=openapi.IN_QUERY,
                description="Conclution filter by start date",
                type=openapi.FORMAT_DATETIME,
            ),
            openapi.Parameter(
                name="end_date",
                in_=openapi.IN_QUERY,
                description="Conclution filter by end date",
                type=openapi.FORMAT_DATETIME,
            ),
            openapi.Parameter(
                name="is_archived",
                in_=openapi.IN_QUERY,
                description="Archived conclutions",
                type=openapi.TYPE_BOOLEAN,
            ),
        ],
    )
    def get(self, request, *args, **kwargs):
        return ConclutionCreateListController(request=request).execute()


class ConclutionDetailUpdateAPIView(APIViewObject):
    permission_classes = [IsOperatorPermission | IsComplainantPermission]
    model = Conclution
    lookup_field = "id"

    @auto_schema(
        controller_map={200: ConclutionDetailUpdateController},
        tags=["Conclution"],
        operation_description="Conclutions detail",
    )
    def get(self, request, *args, **kwargs):
        return ConclutionDetailUpdateController(
            request=request, conclution=self.get_object()
        ).execute()

    @auto_schema(
        controller_map={200: ConclutionDetailUpdateController},
        tags=["Conclution"],
        operation_description="Conclutions update",
    )
    def patch(self, request, *args, **kwargs):
        return ConclutionDetailUpdateController(
            request=request, conclution=self.get_object()
        ).execute()


class ObjectStatisticsAPIView(APIView):
    permission_classes = [IsOperatorPermission]

    @auto_schema(
        controller_map={200: ObjectsQuantityController},
        tags=["Statistics"],
        operation_description="Object Stats",
    )
    def get(self, request, *args, **kwargs):
        return ObjectsQuantityController(request=request).execute()


class FacilityListAPIView(APIView):
    permission_classes = [
        IsOperatorPermission,
    ]

    @auto_schema(
        controller_map={200: FacilityListController},
        tags=["Facility"],
        operation_description="Facility List",
        manual_parameters=[
            openapi.Parameter(
                name="inspector",
                in_=openapi.IN_QUERY,
                description="Filter by inspector ID",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="search",
                in_=openapi.IN_QUERY,
                description="Filter by Task ID and Name",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                name="region",
                in_=openapi.IN_QUERY,
                description="Filter by region ID",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="city",
                in_=openapi.IN_QUERY,
                description="Filter by city ID",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="facility_status",
                in_=openapi.IN_QUERY,
                description="Filter by facility status",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                name="funding_source",
                in_=openapi.IN_QUERY,
                description="Filter by funding source",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="is_camera",
                in_=openapi.IN_QUERY,
                description="Filter by facility is_camera",
                type=openapi.TYPE_BOOLEAN,
            ),
            openapi.Parameter(
                name="customer",
                in_=openapi.IN_QUERY,
                description="Filter facility by customer ID",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="is_archived",
                in_=openapi.IN_QUERY,
                description="Archived facilities",
                type=openapi.TYPE_BOOLEAN,
            ),
            openapi.Parameter(
                name="is_shaffof",
                in_=openapi.IN_QUERY,
                description="Custom facilities filter",
                type=openapi.TYPE_BOOLEAN,
            ),
        ],
    )
    def get(self, request, *args, **kwargs):
        return FacilityListController(request=request).execute()

    @auto_schema(
        controller_map={201: FacilityCRUDController},
        tags=["Facility Create"],
        operation_description="Facility Create",
    )
    def post(self, request, *args, **kwargs):
        return FacilityListController(request=request).execute()


class FacilityCRUDAPIView(APIViewObject):
    permission_classes = [
        IsOperatorPermission,
    ]
    model = Facility
    lookup_field = "id"

    @auto_schema(
        controller_map={200: FacilityCRUDController},
        tags=["Facility"],
        operation_description="Facility Detail",
    )
    def get(self, request, *args, **kwargs):
        return FacilityCRUDController(
            request=request, facility=self.get_object()
        ).execute()

    @auto_schema(
        controller_map={200: FacilityCRUDController},
        operation_description="Facility Update",
        tags=["Facility"],
    )
    def patch(self, request, *args, **kwargs):
        return FacilityCRUDController(
            request=request, facility=self.get_object()
        ).execute()

    @auto_schema(
        controller_map={204: FacilityCRUDController},
        operation_description="Facility Delete",
        tags=["Facility"],
    )
    def delete(self, request, *args, **kwargs):
        return FacilityCRUDController(
            request=request, facility=self.get_object()
        ).execute()


class FacilityOrganizationAPIView(APIViewObject):
    permission_classes = [
        IsOperatorPermission,
    ]
    model = Facility
    lookup_field = "id"

    @auto_schema(
        controller_map={201: OrganizationCreateController},
        tags=["Facility Create"],
        operation_description="Create an organization responsible for Facility. "
        "(ID - facility identifier)",
    )
    def post(self, request, *args, **kwargs):
        return OrganizationCreateController(
            request=request, facility_obj=self.get_object()
        ).execute()


class FacilityOrganizationUpdateDeleteAPIView(APIViewObject):
    permission_classes = [
        IsOperatorPermission,
    ]
    model = Organization
    lookup_field = "id"

    @auto_schema(
        controller_map={200: OrganizationCreateController},
        tags=["Organization"],
        operation_description="Update an organization responsible for Facility."
        "(ID - organization identifier)",
    )
    def patch(self, request, *args, **kwargs):
        return OrganizationUpdateDeleteController(
            request=request, organization_obj=self.get_object()
        ).execute()

    @auto_schema(
        controller_map={204: OrganizationCreateController},
        tags=["Organization"],
        operation_description="Delete organization",
    )
    def delete(self, request, *args, **kwargs):
        return OrganizationUpdateDeleteController(
            request=request, organization_obj=self.get_object()
        ).execute()


class FacilityFileCreateAPIView(APIViewObject):
    permission_classes = [IsOperatorPermission]
    model = Facility
    lookup_field = "id"

    @auto_schema(
        controller_map={201: FacilityFileCreateController},
        tags=["Facility Create"],
        operation_description="Facility File Create",
    )
    def post(self, request, *args, **kwargs):
        return FacilityFileCreateController(
            request=request, facility_obj=self.get_object()
        ).execute()


class FacilityFileUpdateDeleteAPIView(APIViewObject):
    permission_classes = [IsOperatorPermission]
    model = FacilityFile
    lookup_field = "id"

    @auto_schema(
        controller_map={200: FacilityFileUpdateDeleteController},
        tags=["Facility File"],
        operation_description="Facility File Update." "(ID - facility identifier)",
    )
    def patch(self, request, *args, **kwargs):
        return FacilityFileUpdateDeleteController(
            request=request, facility_file_obj=self.get_object()
        ).execute()

    @auto_schema(
        controller_map={204: FacilityFileUpdateDeleteController},
        tags=["Facility File"],
        operation_description="Facility File Delete." "(ID - facility identifier)",
    )
    def delete(self, request, *args, **kwargs):
        return FacilityFileUpdateDeleteController(
            request=request, facility_file_obj=self.get_object()
        ).execute()


class FacilitySyncCreateUpdateAPIView(APIView):
    authentication_classes = [TokenAuthentication]

    @auto_schema(
        controller_map={200: FacilitySyncCreateUpdateController},
        manual_parameters=[
            openapi.Parameter(
                name="type",
                in_=openapi.IN_QUERY,
                description="Facility application type",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="task_id",
                in_=openapi.IN_QUERY,
                description="Facility application task_id",
                type=openapi.TYPE_INTEGER,
            ),
        ],
        tags=["Facility Sync"],
        operation_description="Facility Sync Create Update.",
    )
    def post(self, request, *args, **kwargs):
        return FacilitySyncCreateUpdateController(request).execute()


class ApplicationSyncCreateUpdateAPIView(APIView):
    authentication_classes = [TokenAuthentication]

    @auto_schema(
        controller_map={200: ApplicationSyncCreateUpdateController},
        request_body=SyncCreateUpdateSerializer,
        tags=["Application Sync"],
        operation_description="Application Sync Create Update.",
    )
    def post(self, request, *args, **kwargs):
        return ApplicationSyncCreateUpdateController(request).execute()


class ApplicationListAPIView(APIView):
    permission_classes = [IsOperatorPermission | IsComplainantPermission]

    @auto_schema(
        controller_map={200: ApplicationListController},
        tags=["Applications"],
        operation_description="Applications List",
        manual_parameters=[
            openapi.Parameter(
                name="inspector",
                in_=openapi.IN_QUERY,
                description="Application filter by inspector ID",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="application_type",
                in_=openapi.IN_QUERY,
                description="Application type",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                name="application_status",
                in_=openapi.IN_QUERY,
                description="Application status",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                name="search",
                in_=openapi.IN_QUERY,
                description="Filter by Task ID and Name",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                name="region",
                in_=openapi.IN_QUERY,
                description="Filter by region ID",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="city",
                in_=openapi.IN_QUERY,
                description="Filter by city ID",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="is_archived",
                in_=openapi.IN_QUERY,
                description="Archive applications",
                type=openapi.TYPE_BOOLEAN,
            ),
        ],
    )
    def get(self, request, *args, **kwargs):
        return ApplicationListController(request=request).execute()


class ApplicationDetailAPIView(APIViewObject):
    permission_classes = [IsOperatorPermission | IsComplainantPermission]
    model = Facility
    lookup_field = "id"

    @auto_schema(
        controller_map={200: ApplicationDetailController},
        tags=["Applications"],
        operation_description="Application Detail",
    )
    def get(self, request, *args, **kwargs):
        return ApplicationDetailController(
            request=request, application_obj=self.get_object()
        ).execute()


class ApplicationNewStatusCountListAPIView(APIView):
    permission_classes = [IsOperatorPermission | IsComplainantPermission]
    model = Facility

    @auto_schema(
        controller_map={200: ApplicationNewStatusCountListController},
        tags=["Applications"],
        operation_description="Application New Status",
    )
    def get(self, request, *args, **kwargs):
        return ApplicationNewStatusCountListController(request=request).execute()


class ConclutionInspectorCountListAPIView(APIView):
    permission_classes = [IsOperatorPermission]
    model = Conclution

    @auto_schema(
        controller_map={200: ConclutionInspectorCountListController},
        tags=["Statistics"],
        operation_description="Conclution Count Each Inspector",
        manual_parameters=[
            openapi.Parameter(
                name="search",
                in_=openapi.IN_QUERY,
                description="Conclution inspector search",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                name="start_date",
                in_=openapi.IN_QUERY,
                description="Filter conclutions created from this date",
                type=openapi.TYPE_STRING,
                format=openapi.FORMAT_DATETIME,
                example="2025-10-30T00:00:00+05:00",
            ),
            openapi.Parameter(
                name="end_date",
                in_=openapi.IN_QUERY,
                description="Filter conclutions created up to this date",
                type=openapi.TYPE_STRING,
                format=openapi.FORMAT_DATETIME,
                example="2025-10-31T23:59:59+05:00",
            ),
            openapi.Parameter(
                name="inspector",
                in_=openapi.IN_QUERY,
                description="filter inspector id",
                type=openapi.TYPE_STRING,
            ),
        ],
    )
    def get(self, request, *args, **kwargs):
        return ConclutionInspectorCountListController(request=request).execute()


class ApplicationRegionCountListAPIView(APIView):
    permission_classes = [IsOperatorPermission]
    model = Facility

    @auto_schema(
        controller_map={200: ApplicationRegionCountListController},
        tags=["Statistics"],
        operation_description="Application Count Each Region",
        manual_parameters=[
            openapi.Parameter(
                name="facility_application_type",
                in_=openapi.IN_QUERY,
                description="Filter by application type",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                name="start_date",
                in_=openapi.IN_QUERY,
                description="Filter violation created from this date",
                type=openapi.TYPE_STRING,
                format=openapi.FORMAT_DATETIME,
                example="2025-10-30T00:00:00+05:00",
            ),
            openapi.Parameter(
                name="end_date",
                in_=openapi.IN_QUERY,
                description="Filter violation created up to this date",
                type=openapi.TYPE_STRING,
                format=openapi.FORMAT_DATETIME,
                example="2025-10-31T23:59:59+05:00",
            ),
        ],
    )
    def get(self, request, *args, **kwargs):
        return ApplicationRegionCountListController(request=request).execute()


class ReportApplicationViolationExeclAPIView(APIView):
    permission_classes = [IsOperatorPermission]

    @auto_schema(
        controller_map={200: ReportApplicationViolationExeclController},
        tags=["Statistics"],
        operation_description="Application and violation generate excel",
    )
    def get(self, request, *args, **kwargs):
        return ReportApplicationViolationExeclController(request=request).execute()


class ConclutionInspectorCountExcelAPIView(APIView):
    permission_classes = [IsOperatorPermission]

    @auto_schema(
        controller_map={200: ConclutionInspectorCountExcelController},
        tags=["Statistics"],
        operation_description="Conclution and inspector generate excel",
    )
    def get(self, request, *args, **kwargs):
        return ConclutionInspectorCountExcelController(request=request).execute()


class ApplicationCalendarListAPIView(APIView):
    permission_classes = [IsOperatorPermission]
    model = Facility

    @auto_schema(
        controller_map={200: ApplicationCalendarListController},
        tags=["Applications"],
        operation_description="Application calendar list",
        manual_parameters=[
            openapi.Parameter(
                name="start_date",
                in_=openapi.IN_QUERY,
                description="Filter violation created from this date",
                type=openapi.TYPE_STRING,
                format=openapi.FORMAT_DATETIME,
                example="2025-10-30T00:00:00+05:00",
            ),
            openapi.Parameter(
                name="end_date",
                in_=openapi.IN_QUERY,
                description="Filter violation created up to this date",
                type=openapi.TYPE_STRING,
                format=openapi.FORMAT_DATETIME,
                example="2025-10-31T23:59:59+05:00",
            ),
        ],
    )
    def get(self, request, *args, **kwargs):
        return ApplicationCalendarListController(request=request).execute()


class ConclutionExcelAPIView(APIView):
    model = Conclution

    @auto_schema(
        controller_map={200: ConclutionExcelController},
        tags=["Conclution"],
        operation_description="Conclution excel",
        manual_parameters=[
            openapi.Parameter(
                name="inspector",
                in_=openapi.IN_QUERY,
                description="Conclution filter by inspector ID",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="compliance",
                in_=openapi.IN_QUERY,
                description="Conclution filter by compliance ID",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="facility",
                in_=openapi.IN_QUERY,
                description="Conclution filter by facility ID",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="region",
                in_=openapi.IN_QUERY,
                description="Conclution filter by region ID",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="start_date",
                in_=openapi.IN_QUERY,
                description="Conclution filter by start date",
                type=openapi.FORMAT_DATETIME,
            ),
            openapi.Parameter(
                name="end_date",
                in_=openapi.IN_QUERY,
                description="Conclution filter by end date",
                type=openapi.FORMAT_DATETIME,
            ),
            openapi.Parameter(
                name="is_archived",
                in_=openapi.IN_QUERY,
                description="Archived conclutions",
                type=openapi.TYPE_BOOLEAN,
            ),
        ],
    )
    def get(self, request, *args, **kwargs):
        return ConclutionExcelController(request=request).execute()


class CommissioningApplicationListAPIView(APIView):
    permission_classes = [IsOperatorPermission]
    model = CommissioningApplication

    @auto_schema(
        controller_map={200: CommissioningApplicationListController},
        tags=["Applications"],
        manual_parameters=[
            openapi.Parameter(
                name="region",
                in_=openapi.IN_QUERY,
                description="Commissioning application filter by region",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="is_archived",
                in_=openapi.IN_QUERY,
                description="Commissioning application filter by is_archived",
                type=openapi.TYPE_BOOLEAN,
            ),
            openapi.Parameter(
                name="search",
                in_=openapi.IN_QUERY,
                description="Commissioning application search by customer",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                name="status",
                in_=openapi.IN_QUERY,
                description="Commissioning application filter by status",
                type=openapi.TYPE_STRING,
            ),
        ],
    )
    def get(self, request, *args, **kwargs):
        return CommissioningApplicationListController(request=request).execute()


class CommissioningApplicationDetailAPIView(APIViewObject):
    permission_classes = [IsOperatorPermission]
    model = CommissioningApplication
    lookup_field = "id"

    @auto_schema(
        controller_map={200: CommissioningApplicationDetailController},
        tags=["Applications"],
    )
    def get(self, request, *args, **kwargs):
        return CommissioningApplicationDetailController(
            request=request, application=self.get_object()
        ).execute()


class CustomerListAPIView(APIView):
    permission_classes = [IsOperatorPermission]
    model = Customer

    @auto_schema(
        controller_map={200: CustomerListController},
        tags=["Customer"],
        manual_parameters=[
            openapi.Parameter(
                name="search",
                in_=openapi.IN_QUERY,
                description="Customer search by "
                "identification_number or organization_name",
                type=openapi.TYPE_STRING,
            )
        ],
    )
    def get(self, request, *args, **kwargs):
        return CustomerListController(request=request).execute()


class FacilityCustomCreateAPIView(APIView):
    permission_classes = [IsRepublicOperatorPermission]
    model = Facility

    @auto_schema(
        controller_map={200: FacilityCustomerCreateController},
        tags=["Facility"],
    )
    def post(self, request, *args, **kwargs):
        return FacilityCustomerCreateController(request=request).execute()


class FacilityCustomUpdateDeleteAPIView(APIViewObject):
    permission_classes = [IsRepublicOperatorPermission]
    model = Facility
    lookup_field = "id"

    @auto_schema(
        controller_map={200: FacilityCustomUpdateDeleteController},
        operation_description="Facility custom update",
        tags=["Facility"],
    )
    def patch(self, request, *args, **kwargs):
        return FacilityCustomUpdateDeleteController(
            request=request, facility_obj=self.get_object()
        ).execute()

    @auto_schema(
        controller_map={204: FacilityCustomUpdateDeleteController},
        operation_description="Facility custom delete",
        tags=["Facility"],
    )
    def delete(self, request, *args, **kwargs):
        return FacilityCustomUpdateDeleteController(
            request=request, facility_obj=self.get_object()
        ).execute()


class ConclutionReportPageAPIView(APIView):
    permission_classes = [IsOperatorPermission]

    @auto_schema(
        controller_map={200: ConclutionReportPageController},
        operation_description="Conlcution report page",
        tags=["ReportPage"],
        manual_parameters=[
            openapi.Parameter(
                name="region",
                in_=openapi.IN_QUERY,
                description="Get cities according to region",
                type=openapi.TYPE_INTEGER,
            )
        ],
    )
    def get(self, request, *args, **kwargs):
        return ConclutionReportPageController(request=request).execute()


class ConclutionExcelReportPageAPIView(APIView):
    permission_classes = [IsOperatorPermission]

    @auto_schema(
        controller_map={200: ConclutionExcelReportPageController},
        operation_description="Conlcution excel report page",
        tags=["ReportPage"],
        manual_parameters=[
            openapi.Parameter(
                name="region",
                in_=openapi.IN_QUERY,
                description="Get cities according to region",
                type=openapi.TYPE_INTEGER,
            )
        ],
    )
    def get(self, request, *args, **kwargs):
        return ConclutionExcelReportPageController(request=request).execute()


class ApplicationResultView(APIView):
    permission_classes = [IsOperatorPermission]

    @auto_schema(
        controller_map={200: ApplicationResultController},
        tags=["ReportPage"],
        manual_parameters=[
            openapi.Parameter(
                name="region",
                in_=openapi.IN_QUERY,
                description="Commissioning application " "filter by region",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="type",
                in_=openapi.IN_QUERY,
                description="application filter type "
                "(registration , re_registration , commissioning)",
                type=openapi.TYPE_STRING,
            ),
        ],
    )
    def get(self, request, *args, **kwargs):
        return ApplicationResultController(request=request).execute()


class ApplicationResultExcelView(APIView):
    permission_classes = [IsOperatorPermission]
    model = CommissioningApplication

    @auto_schema(
        controller_map={200: ApplicationResultExcelController},
        tags=["ReportPage"],
        manual_parameters=[
            openapi.Parameter(
                name="region",
                in_=openapi.IN_QUERY,
                description="Commissioning application filter by region",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="type",
                in_=openapi.IN_QUERY,
                description="application filter type "
                "(registration , re_registration , commissioning)",
                type=openapi.TYPE_STRING,
            ),
        ],
    )
    def get(self, request, *args, **kwargs):
        return ApplicationResultExcelController(request=request).execute()


class FacilityRegionCountReportPageView(APIView):
    permission_classes = [IsOperatorPermission]

    @auto_schema(
        controller_map={200: FacilityRegionCountReportPageController},
        tags=["ReportPage"],
        manual_parameters=[
            openapi.Parameter(
                name="region",
                in_=openapi.IN_QUERY,
                description="Commissioning application filter by region",
                type=openapi.TYPE_INTEGER,
            )
        ],
    )
    def get(self, request, *args, **kwargs):
        return FacilityRegionCountReportPageController(request=request).execute()


class FacilityRegionCountReportPageExcelView(APIView):
    permission_classes = [IsOperatorPermission]

    @auto_schema(
        controller_map={200: FacilityRegionCountReportPageExcelController},
        tags=["ReportPage"],
        manual_parameters=[
            openapi.Parameter(
                name="region",
                in_=openapi.IN_QUERY,
                description="Commissioning application filter by region",
                type=openapi.TYPE_INTEGER,
            )
        ],
    )
    def get(self, request, *args, **kwargs):
        return FacilityRegionCountReportPageExcelController(request=request).execute()


class FacilityViolationsCountReportPageView(APIView):
    permission_classes = [IsOperatorPermission]

    @auto_schema(
        controller_map={200: FacilityViolationsCountReportPageController},
        tags=["ReportPage"],
        manual_parameters=[
            openapi.Parameter(
                name="region",
                in_=openapi.IN_QUERY,
                description="Facility filter by region",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="city",
                in_=openapi.IN_QUERY,
                description="Facility filter by city",
                type=openapi.TYPE_INTEGER,
            ),
        ],
    )
    def get(self, request, *args, **kwargs):
        return FacilityViolationsCountReportPageController(request=request).execute()


class FacilityViolationsCountReportPageExcelView(APIView):
    permission_classes = [IsOperatorPermission]

    @auto_schema(
        controller_map={200: FacilityViolationsCountReportPageExcelController},
        tags=["ReportPage"],
        manual_parameters=[
            openapi.Parameter(
                name="region",
                in_=openapi.IN_QUERY,
                description="Facility filter by region",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                name="city",
                in_=openapi.IN_QUERY,
                description="Facility filter by city",
                type=openapi.TYPE_INTEGER,
            ),
        ],
    )
    def get(self, request, *args, **kwargs):
        return FacilityViolationsCountReportPageExcelController(
            request=request
        ).execute()


class FacilityCameraVPNStreamAPIView(APIViewObject):
    permission_classes = [IsOperatorPermission]
    model = Facility
    lookup_field = "id"

    @auto_schema(
        controller_map={200: FacilityCameraVPNStreamController},
        tags=["CameraVPN"],
    )
    def get(self, request, *args, **kwargs):
        return FacilityCameraVPNStreamController(
            request=request, facility_obj=self.get_object()
        ).execute()
