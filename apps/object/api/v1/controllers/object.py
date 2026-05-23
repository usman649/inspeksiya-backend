from django.db import connection
from urllib.request import Request

from io import BytesIO

from openpyxl import Workbook

from rest_framework import status

from apps.authentication.models import User
from apps.core.controllers import BaseCRUDController, BaseController
from apps.device.api.v1.serializers.camera import CameraVPNFacilityShortSerializer
from apps.device.models import CameraVPN, CameraVPNUrl,Camera
from apps.object.api.v1.filters.object_filter import (
    FacilityFilter,
    ApplicationTypeFilter,
    ConclutionInspectorFilter,
    ApplicationRegionFilter,
    ApplicationCalendarFilter,
    ConclutionFilter,
    CommissioningApplicationFilter,
    CustomerFilter,
)
from apps.object.api.v1.serializers import FacilityStatusSerializer
from apps.object.api.v1.serializers.object import (
    FacilityShortSerializer,
    FacilityDetailSerializer,
    FacilityCreateUpdateSerializer,
    OrganizationSerializer,
    OrganizationCreateUpdateSerializer,
    FacilityFileSerializer,
    FacilityFileSerializerCreateUpdateSerializer,
    ObjectStatisticsSerializer,
    ApplicationListSerializer,
    ApplicationDetailSerializer,
    ConclutionSerializer,
    ConclutionCreateSerializer,
    ConclutionDetailSerializer,
    ConclutionUpdateSerializer,
    ConclutionShaffofFinishedSerializer,
    ConclutionInspectorCountSerializer,
    ApplicationRegionCountListSerializer,
    ReportApplicationViolationExeclSerializer,
    ConclutionInspectorExcelSerializer,
    FacilityShaffofSyncParamsSerializer,
    ApplicationCalendarListSerializer,
    ConclutionExcelSerializer,
    CommissioningApplicationListSerializer,
    CommissioningApplicationDetailSerializer,
    CustomerListSerializer,
    ConclutionReportPageSerializer,
    FacilityCustomCreateUpdateSerializer,
    ApplicationStatusSerializer,
    FacilityCameraVPNStreamSerializer,
    RegionSerializer
)
from apps.object.api.v1.tasks import (
    send_telegram_notification,
    process_facility_sync_task,
    process_commissioning_sync_task,
)
from apps.object.models import (
    Facility,
    Organization,
    FacilityFile,
    Region,
    Conclution,
    CommissioningApplication,
    Customer,
    City,
)
from apps.violation.models import Violation
from rest_framework.response import Response
from django.db.models import Count, Sum, F, Q, Subquery, IntegerField, OuterRef, Func
from django.db.models.functions import Coalesce
from apps.core.exceptions import (
    ConclutionEndedAtTimeException,
    VPNServiceUnavailableException,
    ValidationError,
)
from datetime import datetime
import csv
from io import StringIO
from django.http import HttpResponse
from django.conf import settings
import requests
import logging
from apps.core.utils import save_log, make_payload_values_for_update
from apps.core.models import Log
import os
from itertools import chain
from django.db.models.expressions import RawSQL

logger = logging.getLogger(__name__)


class ConclutionCreateListController(BaseCRUDController):
    response_serializer_class = ConclutionSerializer
    serializer_class = ConclutionCreateSerializer

    def get_queryset(self):
        user = self.request.user
        if user.get_role() in [
            User.UserRoles.SUPERADMIN,
            User.UserRoles.REPUBLIC_HR,
            User.UserRoles.REPUBLIC_OPERATOR,
        ]:
            qs = Conclution.objects.select_related(
                "facility__city__region", "facility__city"
            )
        else:
            qs = Conclution.objects.filter(
                facility__city__region=user.region
            ).select_related("facility__city", "facility__city__region")
        return qs

    def get(self, *args, **kwargs):
        conclutions = ConclutionFilter(
            self.request.query_params, queryset=self.get_queryset()
        ).qs
        return self.get_paginated_response(
            queryset=conclutions, context={"request": self.request}
        )

    def post(self, *args, **kwargs):
        serializer = self.serializer_class(data=self.request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        new = serializer.data
        save_log(
            log_type=Log.LogType.CONCLUSION,
            method=Log.Method.POST,
            action=Log.Action.ADD,
            integration_name="Shaffof",
            payload={"data": new},
        )

        return self.get_response_object(
            context={"request": self.request},
            status_code=status.HTTP_201_CREATED,
        )


class ConclutionShaffofFinishedController(BaseController):
    response_serializer_class = ConclutionSerializer
    serializer_class = ConclutionShaffofFinishedSerializer

    def _execute(self, *args, **kwargs):
        serializer = self.serializer_class(
            data=self.request.data, context={"request": self.request}
        )
        serializer.is_valid(raise_exception=True)
        conclution = Conclution.objects.filter(
            inspector_id=serializer.validated_data.get("inspector").id
        ).first()
        if conclution.ended_at:
            raise ConclutionEndedAtTimeException()

        conclution.ended_at = datetime.now()
        conclution.save(update_fields=["ended_at"])

        payload = {
            "id": conclution.id,
            "values": [
                {"field_name": "ended_at", "old": None, "new": str(conclution.ended_at)}
            ],
        }
        save_log(
            user=self.request.user.id,
            log_type=Log.LogType.CONCLUSION,
            action=Log.Action.UPDATE,
            method=Log.Method.PATCH,
            payload=payload,
        )

        return self.get_response_object(context={"request": self.request})


class ConclutionDetailUpdateController(BaseCRUDController):
    response_serializer_class = ConclutionDetailSerializer
    serializer_class = ConclutionUpdateSerializer

    def __init__(self, request: Request, conclution: Conclution):
        super().__init__(request)
        self.conclution = conclution

    def get(self, *args, **kwargs):
        return self.get_response_object(
            self.conclution, context={"request": self.request}
        )

    def patch(self, *args, **kwargs):
        old = self.serializer_class(self.conclution).data
        serializer = self.serializer_class(
            instance=self.conclution,
            data=self.request.data,
            context={"request": self.request},
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()

        new = serializer.data
        save_log(
            log_type=Log.LogType.CONCLUSION,
            method=Log.Method.PATCH,
            action=Log.Action.UPDATE,
            user=self.request.user.id,
            payload={"values": make_payload_values_for_update(old=old, new=new)},
        )

        return self.get_response_object(
            self.conclution, context={"request": self.request}
        )


class ObjectsQuantityController(BaseController):
    response_serializer_class = ObjectStatisticsSerializer

    def _execute(self, *args, **kwargs):
        user = self.request.user
        active_statuses = ('in_process', 'freezed', 'stopped')
        fac_type = Facility.FacilityApplicationType.FACILITY

        region_filter = ""
        params = [active_statuses, fac_type]

        if user.role not in [User.UserRoles.REPUBLIC_OPERATOR, User.UserRoles.SUPERADMIN]:
            region_filter = "WHERE r.id = %s"
            params.append(user.region.id)

        sql = f"""
        SELECT 
            r.id, r.name, r.region_choices, r.shaffof_region_id,
            COUNT(DISTINCT f.id) AS facility_quantity,
            COALESCE(SUM(cam.total_ch), 0) AS camera_quantity,
            COALESCE(SUM(vpn.total_urls), 0) AS camera_vpn_quantity,
            COUNT(DISTINCT CASE WHEN cam.total_ch > 0 OR vpn.total_urls > 0 THEN f.id END) AS has_camera_count
        FROM {Region._meta.db_table} r
        LEFT JOIN {Facility._meta.db_table} f 
            ON f.region_id = r.id 
            AND f.status IN %s 
            AND f.facility_application_type = %s
        LEFT JOIN (
            SELECT facility_id, SUM(channel) as total_ch 
            FROM {Camera._meta.db_table} 
            WHERE is_active = TRUE 
            GROUP BY facility_id
        ) cam ON cam.facility_id = f.id
        LEFT JOIN (
            SELECT cvp.facility_id, COUNT(cvu.id) as total_urls
            FROM {CameraVPN._meta.db_table} cvp
            JOIN {CameraVPNUrl._meta.db_table} cvu ON cvu.camera_vpn_id = cvp.id
            WHERE cvp.is_active = TRUE
            GROUP BY cvp.facility_id
        ) vpn ON vpn.facility_id = f.id

        {region_filter}
        GROUP BY r.id, r.name, r.region_choices, r.shaffof_region_id
        ORDER BY r.id
        """

        regions = list(Region.objects.raw(sql, params))

        data = {
            "facility_quantity": sum(r.facility_quantity for r in regions),
            "facility_with_camera": sum(r.has_camera_count for r in regions),
            "total_camera_quantity": sum(r.camera_quantity for r in regions),
            "total_vpn_camera_quantity": sum(r.camera_vpn_quantity for r in regions),
            "regions_facility_quantity": RegionSerializer(regions, many=True).data,
        }

        return self.get_response_object(obj=data, context={"request": self.request})



        if user.role in [User.UserRoles.REPUBLIC_OPERATOR, User.UserRoles.SUPERADMIN]:
            camera_channel_map = dict(
                Camera.objects.filter(
                    is_active=True,
                    facility__facility_application_type=Facility.FacilityApplicationType.FACILITY,
                )
                .values("facility__region_id")
                .annotate(total=Sum("channel"))
                .values_list("facility__region_id", "total")
            )

            total_objects = (
                Region.objects.all()
                .annotate(
                    facility_quantity=Count(
                        "facilities_region",
                        distinct=True,
                        filter=Q(
                            facilities_region__facility_application_type=Facility.FacilityApplicationType.FACILITY
                        )
                    ),
                    camera_vpn_quantity=Coalesce(
                        Count(
                            "facilities_region__cameras_vpn_facility__camera_vpn_urls",
                            distinct=True,
                            filter=Q(
                                facilities_region__cameras_vpn_facility__is_active=True,
                                facilities_region__facility_application_type=Facility.FacilityApplicationType.FACILITY
                            ),
                        ),
                        0,
                    ),
                )
                .values("id", "name", "region_choices", "facility_quantity", "camera_vpn_quantity")
            )

            facility_camera = (
                Facility.objects.filter(
                    Q(cameras__is_active=True) |
                    Q(cameras_vpn_facility__is_active=True, cameras_vpn_facility__camera_vpn_urls__isnull=False)
                )
                .filter(
                    facility_application_type=Facility.FacilityApplicationType.FACILITY,
                )
                .distinct().count()
            )
        else:
            camera_channel_map = dict(
                Camera.objects.filter(
                    is_active=True,
                    facility__region=user.region,
                    facility__facility_application_type=Facility.FacilityApplicationType.FACILITY,
                )
                .values("facility__region_id")
                .annotate(total=Sum("channel"))
                .values_list("facility__region_id", "total")
            )

            total_objects = (
                Region.objects.filter(id=user.region.id)
                .annotate(
                    facility_quantity=Count(
                        "facilities_region",
                        distinct=True,
                        filter=Q(
                            facilities_region__facility_application_type=Facility.FacilityApplicationType.FACILITY
                        )
                    ),
                    camera_vpn_quantity=Coalesce(
                        Count(
                            "facilities_region__cameras_vpn_facility__camera_vpn_urls",
                            distinct=True,
                            filter=Q(
                                facilities_region__cameras_vpn_facility__is_active=True,
                                facilities_region__facility_application_type=Facility.FacilityApplicationType.FACILITY
                            ),
                        ),
                        0,
                    ),
                )
                .values("id", "name", "region_choices", "facility_quantity", "camera_vpn_quantity")
            )

            facility_camera = (
                Facility.objects.filter(region=user.region)
                .filter(
                    Q(cameras__is_active=True) |
                    Q(cameras_vpn_facility__is_active=True, cameras_vpn_facility__camera_vpn_urls__isnull=False)
                )
                .filter(
                    facility_application_type=Facility.FacilityApplicationType.FACILITY,
                )
                .distinct().count()
            )

        regions_data = [
            {**item, "camera_quantity": camera_channel_map.get(item["id"], 0)}
            for item in total_objects
        ]

        total_object = total_objects.aggregate(
            total_f=Sum("facility_quantity"),
            total_v=Sum("camera_vpn_quantity"),
        )

        return self.get_response_object(
            obj={
                "facility_quantity": total_object.get("total_f") or 0,
                "facility_with_camera": facility_camera,
                "total_camera_quantity": sum(camera_channel_map.values()),
                "total_vpn_camera_quantity": total_object.get("total_v") or 0,
                "regions_facility_quantity": regions_data,
            },

            context={"request": self.request},
        )


class FacilityListController(BaseCRUDController):
    response_serializer_class = FacilityShortSerializer
    serializer_class = FacilityCreateUpdateSerializer

    def get_queryset(self):
        user = self.request.user
        if user.get_role() in [
            User.UserRoles.SUPERADMIN,
            User.UserRoles.REPUBLIC_COMPLAINANT,
            User.UserRoles.REPUBLIC_OPERATOR,
        ]:
            facility_objects = (
                Facility.objects.filter(facility_application_type="facility")
                .select_related("inspector", "city", "inspector__inspector_body_cam")
                .prefetch_related("files", "responsible_organizations")
            ).annotate(
                cameras_count=Sum("cameras__channel", filter=Q(cameras__is_active=True))
            )
        else:
            facility_objects = (
                Facility.objects.filter(
                    region=user.region, facility_application_type="facility"
                )
                .select_related("inspector", "city", "inspector__inspector_body_cam")
                .prefetch_related("files", "responsible_organizations")
            ).annotate(
                cameras_count=Sum("cameras__channel", filter=Q(cameras__is_active=True))
            )
        return facility_objects

    def get(self, *args, **kwargs):
        filterset = FacilityFilter(
            self.request.query_params, queryset=self.get_queryset()
        )
        facility_objects = filterset.qs
        return self.get_paginated_response(
            facility_objects,
            context={"request": self.request},
        )

    def post(self, *args, **kwargs):
        serializer = self.serializer_class(data=self.request.data)
        serializer.is_valid(raise_exception=True)
        facility = serializer.save()
        return self.get_response_object(
            facility,
            context={"request": self.request},
            status_code=status.HTTP_201_CREATED,
        )


class FacilityCRUDController(BaseCRUDController):
    response_serializer_class = FacilityDetailSerializer
    serializer_class = FacilityCreateUpdateSerializer

    def __init__(self, request: Request, facility: Facility):
        super().__init__(request)
        self.facility = facility

    def get(self, *args, **kwargs) -> Response:
        return self.get_response_object(
            self.facility, context={"request": self.request}
        )

    def patch(self, *args, **kwargs) -> Response:
        serializer = FacilityCreateUpdateSerializer(
            instance=self.facility,
            data=self.request.data,
            context={"request": self.request},
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return self.get_response_object(
            self.facility, context={"request": self.request}
        )

    def delete(self, *args, **kwargs) -> Response:
        self.facility.delete()
        return self.get_response_object(
            context={"request": self.request}, status_code=status.HTTP_204_NO_CONTENT
        )


class OrganizationCreateController(BaseController):
    response_serializer_class = OrganizationSerializer
    serializer_class = OrganizationCreateUpdateSerializer

    def __init__(self, request: Request, facility_obj: Facility):
        super().__init__(request)
        self.facility_obj = facility_obj

    def _execute(self, *args, **kwargs):
        serializer = self.serializer_class(data=self.request.data)
        serializer.is_valid(raise_exception=True)
        organization = serializer.save(facility=self.facility_obj)
        return self.get_response_object(
            organization,
            status_code=status.HTTP_201_CREATED,
            context={"request": self.request},
        )


class OrganizationUpdateDeleteController(BaseCRUDController):
    response_serializer_class = OrganizationSerializer
    serializer_class = OrganizationCreateUpdateSerializer

    def __init__(self, request: Request, organization_obj: Organization):
        super().__init__(request)
        self.organization_obj = organization_obj

    def patch(self, *args, **kwargs) -> Response:
        serializer = self.serializer_class(
            data=self.request.data,
            instance=self.organization_obj,
            context={"request": self.request},
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        organization = serializer.save()
        return self.get_response_object(
            organization,
            status_code=status.HTTP_200_OK,
            context={"request": self.request},
        )

    def delete(self, *args, **kwargs) -> Response:
        self.organization_obj.delete()
        return self.get_response_object(status_code=status.HTTP_204_NO_CONTENT)


class FacilityFileCreateController(BaseController):
    response_serializer_class = FacilityFileSerializer
    serializer_class = FacilityFileSerializerCreateUpdateSerializer

    def __init__(self, request: Request, facility_obj: Facility):
        super().__init__(request)
        self.facility_obj = facility_obj

    def _execute(self, *args, **kwargs):
        serializer = self.serializer_class(data=self.request.data)
        serializer.is_valid(raise_exception=True)
        facility_file = serializer.save(facility=self.facility_obj)
        return self.get_response_object(
            facility_file,
            status_code=status.HTTP_201_CREATED,
            context={"request": self.request},
        )


class FacilityFileUpdateDeleteController(BaseCRUDController):
    response_serializer_class = FacilityFileSerializer
    serializer_class = FacilityFileSerializerCreateUpdateSerializer

    def __init__(self, request: Request, facility_file_obj: FacilityFile):
        super().__init__(request)
        self.facility_file_obj = facility_file_obj

    def patch(self, *args, **kwargs) -> Response:
        serializer = self.serializer_class(
            data=self.request.data,
            instance=self.facility_file_obj,
            partial=True,
            context={"request": self.request},
        )
        serializer.is_valid(raise_exception=True)
        facility_file = serializer.save()
        return self.get_response_object(
            facility_file,
            status_code=status.HTTP_200_OK,
            context={"request": self.request},
        )

    def delete(self, *args, **kwargs) -> Response:
        self.facility_file_obj.delete()
        return self.get_response_object(status_code=status.HTTP_204_NO_CONTENT)


class FacilitySyncCreateUpdateController(BaseCRUDController):

    def post(self, *args, **kwargs):
        params = self.request.query_params
        serializer = FacilityShaffofSyncParamsSerializer(
            data=params, context={"request": self.request}
        )
        serializer.is_valid(raise_exception=True)

        type_value = serializer.validated_data.get("type")
        task_id = serializer.validated_data.get("task_id")

        import threading

        def queue_task():
            try:
                if type_value == 4:
                    process_commissioning_sync_task.delay(
                        type_value=type_value, task_id=task_id
                    )
                else:
                    process_facility_sync_task.delay(
                        type_value=type_value, task_id=task_id
                    )
                logger.info(f"Background task queued - task_id: {task_id}")
            except Exception as e:
                logger.error(f"Failed to queue task - task_id: {task_id}, error: {e}")
                telegram_msg = (
                    f"Shaffof task_id: {task_id}, type: {type_value}\n"
                    f"ZeroDev status: ERROR - Failed to queue task: {str(e)}"
                )
                send_telegram_notification(telegram_msg)

        thread = threading.Thread(target=queue_task, daemon=True)
        thread.start()

        return self.get_response_object(
            obj={"message": "Request accepted", "task_id": task_id},
            status_code=status.HTTP_200_OK,
            context={"request": self.request},
        )


class ApplicationSyncCreateUpdateController(BaseCRUDController):

    def post(self, *args, **kwargs):
        message = "Shaffof send new application sync request"
        try:
            requests.get(settings.TELEGRAM_API_URL + message)
        except Exception as e:
            f"Failed while sending request to telegram client: {e}"
        return self.get_response_object(
            status_code=status.HTTP_201_CREATED, context={"request": self.request}
        )


class ApplicationListController(BaseController):
    response_serializer_class = ApplicationListSerializer

    def get_queryset(self):
        user = self.request.user
        statuses = [
            Facility.FacilityApplicationStatusType.NEW,
            Facility.FacilityApplicationStatusType.INSPECTOR,
            Facility.FacilityApplicationStatusType.REGISTER,
            Facility.FacilityApplicationStatusType.INSPECTOR_DIRECTOR,
        ]
        if user.get_role() in [
            User.UserRoles.SUPERADMIN,
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.REPUBLIC_COMPLAINANT,
        ]:
            return (
                Facility.objects.filter(application_status__in=statuses)
                .exclude(facility_application_type="facility")
                .select_related("region", "city")
            )
        else:
            return (
                Facility.objects.filter(region=user.region)
                .filter(
                    application_status__in=statuses,
                )
                .select_related("region", "city")
                .exclude(
                    facility_application_type="facility",
                )
            )

    def get_queryset_archive(self):
        user = self.request.user
        archived_statuses = [
            Facility.FacilityApplicationStatusType.ACCEPTED,
            Facility.FacilityApplicationStatusType.REJECTED,
            Facility.FacilityApplicationStatusType.CANCELLED,
        ]
        if user.get_role() in [
            User.UserRoles.SUPERADMIN,
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.REPUBLIC_COMPLAINANT,
        ]:
            return (
                Facility.objects.filter(application_status__in=archived_statuses)
                .exclude(facility_application_type="facility")
                .select_related("region", "city")
            )
        else:
            return (
                Facility.objects.filter(region=user.region)
                .filter(
                    application_status__in=archived_statuses,
                )
                .exclude(facility_application_type="facility")
                .select_related("region", "city")
            )

    def _execute(self, *args, **kwargs):
        params = self.request.query_params
        if params.get("is_archived") and params.get("is_archived") in [
            "1",
            "true",
            "True",
            1,
            True,
        ]:
            applications = ApplicationTypeFilter(
                params, queryset=self.get_queryset_archive()
            ).qs
        else:
            applications = ApplicationTypeFilter(
                params, queryset=self.get_queryset()
            ).qs

        return self.get_paginated_response(
            applications, context={"request": self.request}
        )


class ApplicationDetailController(BaseController):
    response_serializer_class = ApplicationDetailSerializer

    def __init__(self, request: Request, application_obj: Facility):
        super().__init__(request)
        self.application_obj = application_obj

    def _execute(self, *args, **kwargs):
        return self.get_response_object(
            obj=self.application_obj, context={"request": self.request}
        )


class ApplicationNewStatusCountListController(BaseController):
    def get_queryset(self):
        statuses = [
            Facility.FacilityApplicationStatusType.NEW,
            Facility.FacilityApplicationStatusType.INSPECTOR,
            Facility.FacilityApplicationStatusType.REGISTER,
            Facility.FacilityApplicationStatusType.INSPECTOR_DIRECTOR,
        ]
        user = self.request.user
        qs = (
            Facility.objects.filter(application_status__in=statuses)
            .exclude(
                facility_application_type=Facility.FacilityApplicationType.FACILITY
            )
            .select_related("city", "city__region", "inspector")
            .filter()
        )

        if user.role not in [
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.SUPERADMIN,
        ]:
            qs = qs.filter(region=user.region)

        return qs

    def _execute(self, *args, **kwargs):
        base_status = CommissioningApplication.CommissioningApplicationStatus
        statuses = [
            base_status.NEW,
            base_status.ASSIGN_OBJECT,
            base_status.SENT_TO_ORGANIZATION,
            base_status.AT_INSPECTOR,
            base_status.AT_OPERATOR,
            base_status.BOSS_REVIEWING,
            base_status.SENT_TO_DEPARTMENT,
        ]
        qs = self.get_queryset()

        counts = dict(
            qs.values("facility_application_type")
            .annotate(total=Count("id"))
            .values_list("facility_application_type", "total")
        )

        commissioning_count = CommissioningApplication.objects.filter(
            status__in=statuses
        ).count()

        counts["commissioning"] = commissioning_count

        return Response(counts, status=status.HTTP_200_OK)


class ConclutionInspectorCountListController(BaseController):
    response_serializer_class = ConclutionInspectorCountSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role in [
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.SUPERADMIN,
        ]:
            return Conclution.objects.select_related(
                "inspector",
                "compliance",
                "facility",
                "facility__city",
                "facility__city__region",
            )
        return Conclution.objects.filter(facility__region=user.region).select_related(
            "inspector",
            "compliance",
            "facility",
            "facility__city",
            "facility__city__region",
        )

    def _execute(self, *args, **kwargs):
        conclutions = ConclutionInspectorFilter(
            self.request.query_params, queryset=self.get_queryset()
        ).qs

        response = conclutions.values(
            inspector_pk=F("inspector__id"),
            full_name=F("inspector__full_name"),
            phone_number=F("inspector__phone_number"),
            region=F("inspector__region__name"),
        ).annotate(count=Count("id"))

        return self.get_paginated_response(response, context={"request": self.request})


class ApplicationRegionCountListController(BaseController):
    response_serializer_class = ApplicationRegionCountListSerializer

    def get_queryset(self):
        applications = (
            Facility.objects.exclude(facility_application_type="facility")
            .filter(
                facility_application_type__in=[
                    Facility.FacilityApplicationType.REGISTRATION,
                    Facility.FacilityApplicationType.COMMISSIONING,
                ]
            )
            .select_related("inspector", "region", "city")
        )
        user = self.request.user
        if user.role in [
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.SUPERADMIN,
        ]:
            return applications
        return applications.filter(region=user.region)

    def get_queryset_regions(self):
        user = self.request.user
        if user.role not in [
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.SUPERADMIN,
        ]:
            all_regions = Region.objects.filter(name=user.region)
        else:
            all_regions = Region.objects.all()
        return all_regions

    def _execute(self, *args, **kwargs):
        applications = ApplicationRegionFilter(
            self.request.query_params, queryset=self.get_queryset()
        ).qs
        region_counts = applications.values(region_name=F("region__name")).annotate(
            count=Count("id")
        )
        region_count_dict = {r["region_name"]: r["count"] for r in region_counts}
        response = [
            {"region": region.name, "count": region_count_dict.get(region.name, 0)}
            for region in self.get_queryset_regions()
        ]
        return self.get_response(response, many=True, context={"request": self.request})


class ReportApplicationViolationExeclController(BaseController):
    response_serializer_class = ReportApplicationViolationExeclSerializer

    def get_queryset_applications(self):
        user = self.request.user
        if user.role in [
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.SUPERADMIN,
        ]:
            return Facility.objects.exclude(
                facility_application_type="facility"
            ).select_related("city", "region")
        return (
            Facility.objects.filter(region=user.region)
            .exclude(facility_application_type="facility")
            .select_related("city", "region")
        )

    def get_queryset_violations(self):
        user = self.request.user
        if user.role in [
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.SUPERADMIN,
        ]:
            return Violation.objects.select_related(
                "facility",
                "facility__city",
                "facility__city__region",
            )
        return Violation.objects.filter(facility__region=user.region).select_related(
            "facility",
            "facility__city",
            "facility__region",
        )

    def _execute(self, *args, **kwargs):
        applications = self.get_queryset_applications()
        violations = self.get_queryset_violations()

        app_reg = (
            applications.filter(
                facility_application_type=Facility.FacilityApplicationType.REGISTRATION
            )
            .values(region_name=F("region__name"))
            .annotate(total_registration=Count("id"))
        )
        app_comm = (
            applications.filter(
                facility_application_type=Facility.FacilityApplicationType.COMMISSIONING
            )
            .values(region_name=F("region__name"))
            .annotate(total_commissioning=Count("id"))
        )
        viol = violations.values(region_name=F("facility__region__name")).annotate(
            total_violations=Count("id")
        )

        data = {}
        for row in app_reg:
            data[row["region_name"]] = {
                "total_application_registration": row["total_registration"],
                "total_application_commissioning": 0,
                "total_violations": 0,
            }

        for row in app_comm:
            region = row["region_name"]
            if region not in data:
                data[region] = {
                    "total_application_registration": 0,
                    "total_application_commissioning": 0,
                    "total_violations": 0,
                }
            data[region]["total_application_commissioning"] = row["total_commissioning"]

        for row in viol:
            region = row["region_name"]
            if region not in data:
                data[region] = {
                    "total_application_registration": 0,
                    "total_application_commissioning": 0,
                    "total_violations": 0,
                }
            data[region]["total_violations"] = row["total_violations"]

        output = StringIO()
        writer = csv.writer(output, delimiter="\t")

        writer.writerow(
            [
                "Regions",
                "Application Registration",
                "Application Commissioning",
                "Violations",
            ]
        )

        for region, counts in data.items():
            writer.writerow(
                [
                    region,
                    counts["total_application_registration"],
                    counts["total_application_commissioning"],
                    counts["total_violations"],
                ]
            )

        response = HttpResponse(
            output.getvalue(),
            content_type="application/vnd.ms-excel",
        )
        response["Content-Disposition"] = 'attachment; filename="region_report.xls"'

        return response


class ConclutionInspectorCountExcelController(BaseController):
    response_serializer_class = ConclutionInspectorExcelSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role in [
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.SUPERADMIN,
        ]:
            return Conclution.objects.select_related(
                "inspector",
                "compliance",
                "facility",
                "facility__city",
                "facility__city__region",
            )
        return Conclution.objects.filter(facility__region=user.region).select_related(
            "inspector",
            "compliance",
            "facility",
            "facility__city",
            "facility__city__region",
        )

    def _execute(self, *args, **kwargs):
        conclutions = self.get_queryset()
        data = conclutions.values(
            inspector_full_name=F("inspector__full_name")
        ).annotate(total=Count("id"))

        output = StringIO()
        writer = csv.writer(output, delimiter="\t")

        writer.writerow(
            [
                "Inspectors",
                "Conclutions",
            ]
        )

        for row in data:
            writer.writerow(
                [
                    (
                        row["inspector_full_name"]
                        if row["inspector_full_name"]
                        else "Unknown"
                    ),
                    row["total"],
                ]
            )

        response = HttpResponse(
            output.getvalue(),
            content_type="application/vnd.ms-excel",
        )
        response["Content-Disposition"] = (
            'attachment; filename="inspector_conclution_report.xls"'
        )

        return response


class ApplicationCalendarListController(BaseController):
    response_serializer_class = ApplicationCalendarListSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role in [
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.SUPERADMIN,
        ]:
            return Facility.objects.exclude(
                facility_application_type="facility"
            ).filter(application_status=(Facility.FacilityApplicationStatusType.NEW))
        return (
            Facility.objects.filter(region=user.region)
            .exclude(facility_application_type="facility")
            .filter(application_status=(Facility.FacilityApplicationStatusType.NEW))
        )

    def _execute(self, *args, **kwargs):
        applications = ApplicationCalendarFilter(
            self.request.query_params, queryset=self.get_queryset()
        ).qs
        applications = applications.annotate(
            registration=Count(
                "id", filter=Q(facility_application_type="registration")
            ),
            re_registration=Count(
                "id", filter=Q(facility_application_type="re_registration")
            ),
            commissioning=Count(
                "id", filter=Q(facility_application_type="commissioning")
            ),
        )
        return self.get_response(
            applications, many=True, context={"request": self.request}
        )


class ConclutionExcelController(BaseController):
    response_serializer_class = ConclutionExcelSerializer

    def get_queryset(self):
        user = self.request.user
        if user.get_role() in [
            User.UserRoles.SUPERADMIN,
            User.UserRoles.REPUBLIC_HR,
            User.UserRoles.REPUBLIC_OPERATOR,
        ]:
            qs = Conclution.objects.all()
        else:
            qs = Conclution.objects.filter(facility__region=user.region)
        return qs

    def get_language(self):
        language = self.request.META.get("HTTP_ACCEPT_LANGUAGE", "").strip()
        return language or "en"

    def get_excel_translations(self, language):
        translations = {
            "en": {
                "headers": [
                    "Conclusion ID",
                    "Created At",
                    "Ended At",
                    "Inspector Name",
                    "Compliance Name",
                    "Facility Name",
                    "Facility Status",
                    "Region",
                    "City",
                    "Application Number",
                    "Comment",
                ],
                "filename": "conclusion.xls",
            },
            "ru": {
                "headers": [
                    "ID заключения",
                    "Дата создания",
                    "Дата окончания",
                    "Имя инспектора",
                    "Название компленса",
                    "Название объекта",
                    "Статус объекта",
                    "Регион",
                    "Город",
                    "Номер заявки",
                    "Комментарий",
                ],
                "filename": "заключение.xls",
            },
            "uz": {
                "headers": [
                    "Xulosa ID",
                    "Yaratilgan sana",
                    "Tugagan sana",
                    "Inspektor nomi",
                    "Kompleyns nomi",
                    "Ob'ekt nomi",
                    "Ob'ekt holati",
                    "Hudud",
                    "Shahar",
                    "Ariza raqami",
                    "Izoh",
                ],
                "filename": "xulosa.xls",
            },
            "uz-Cyrl": {
                "headers": [
                    "Хулоса ID",
                    "Яратилган сана",
                    "Тугаган сана",
                    "Инспектор номи",
                    "Комплаенс номи",
                    "Объект номи",
                    "Объект ҳолати",
                    "Ҳудуд",
                    "Шаҳар",
                    "Ариза рақами",
                    "Изоҳ",
                ],
                "filename": "хулоса.xls",
            },
        }

        return translations.get(language, translations["en"])

    def get_facility_status_translations(self, language):
        status_translations = {
            "en": {
                "in_process": "In Process",
                "freezed": "Freezed",
                "stopped": "Stopped",
                "finished": "Finished",
                "cancelled": "Cancelled",
            },
            "ru": {
                "in_process": "В процессе",
                "freezed": "Заморожен",
                "stopped": "Остановлен",
                "finished": "Завершен",
                "cancelled": "Отменен",
            },
            "uz": {
                "in_process": "Jarayonda",
                "freezed": "Muzlatilgan",
                "stopped": "To'xtatilgan",
                "finished": "Yakunlangan",
                "cancelled": "Bekor qilingan",
            },
            "uz-Cyrl": {
                "in_process": "Жараёнда",
                "freezed": "Музлатилган",
                "stopped": "Тўхтатилган",
                "finished": "Якунланган",
                "cancelled": "Бекор қилинган",
            },
        }

        return status_translations.get(language, status_translations["en"])

    def get_translated_status(self, facility, language):
        if not facility or not facility.status:
            return "-"

        status_translations = self.get_facility_status_translations(language)
        return status_translations.get(facility.status)

    def _execute(self, *args, **kwargs):
        conclutions = ConclutionFilter(
            self.request.query_params,
            queryset=self.get_queryset().select_related(
                "inspector",
                "compliance",
                "facility",
                "facility__region",
                "facility__city",
            ),
        ).qs

        language = self.get_language()
        translation = self.get_excel_translations(language)

        output = StringIO()
        writer = csv.writer(output, delimiter="\t")

        writer.writerow(translation["headers"])

        for conclution in conclutions:
            writer.writerow(
                [
                    conclution.id,
                    (
                        conclution.created_at.strftime("%Y-%m-%d %H:%M:%S")
                        if conclution.created_at
                        else "-"
                    ),
                    (
                        conclution.ended_at.strftime("%Y-%m-%d %H:%M:%S")
                        if conclution.ended_at
                        else "-"
                    ),
                    (conclution.inspector.full_name if conclution.inspector else "-"),
                    (conclution.compliance.full_name if conclution.compliance else "-"),
                    (conclution.facility.name if conclution.facility else "-"),
                    self.get_translated_status(conclution.facility, language),
                    (
                        conclution.facility.region.name
                        if conclution.facility and conclution.facility.region
                        else "-"
                    ),
                    (
                        conclution.facility.city.name
                        if conclution.facility and conclution.facility.city
                        else "-"
                    ),
                    (conclution.facility.task_id if conclution.facility else "-"),
                    conclution.comment or "-",
                ]
            )

        response = HttpResponse(
            output.getvalue(),
            content_type="application/vnd.ms-excel",
        )
        response["Content-Disposition"] = 'attachment; filename="conclusion.xls"'

        return response


class CommissioningApplicationListController(BaseController):
    response_serializer_class = CommissioningApplicationListSerializer
    serializer_class = CommissioningApplicationListSerializer

    def get_queryset(self):
        user = self.request.user
        if user.get_role() in [
            User.UserRoles.SUPERADMIN,
            User.UserRoles.REPUBLIC_OPERATOR,
        ]:
            return CommissioningApplication.objects.all()
        return CommissioningApplication.objects.filter(region=user.region)

    def _execute(self, *args, **kwargs):
        applications = self.get_queryset()
        applications = CommissioningApplicationFilter(
            self.request.query_params, queryset=applications
        ).qs
        return self.get_paginated_response(
            applications, context={"request": self.request}
        )


class CommissioningApplicationDetailController(BaseCRUDController):
    response_serializer_class = CommissioningApplicationDetailSerializer

    def __init__(self, request: Request, application: CommissioningApplication):
        super().__init__(request)
        self.application = application

    def get(self, *args, **kwargs) -> Response:
        return self.get_response_object(
            self.application,
            context={"request": self.request},
            status_code=status.HTTP_200_OK,
        )


class CustomerListController(BaseController):
    response_serializer_class = CustomerListSerializer

    def _execute(self, *args, **kwargs):
        customers = Customer.objects.all()
        customers = CustomerFilter(self.request.query_params, queryset=customers).qs
        return self.get_response(
            customers, many=True, context={"request": self.request}
        )


class FacilityCustomerCreateController(BaseController):
    serializer_class = FacilityCustomCreateUpdateSerializer

    def _execute(self, *args, **kwargs):
        serializer = self.serializer_class(data=self.request.data)
        serializer.is_valid(raise_exception=True)
        facility = serializer.save()
        save_log(
            log_type=Log.LogType.FACILITY,
            method=Log.Method.POST,
            action=Log.Action.ADD,
            user=self.request.user.id,
            payload={"data": serializer.data},
        )

        return self.get_response_object(
            facility,
            context={"request": self.request},
            status_code=status.HTTP_201_CREATED,
        )


class FacilityCustomUpdateDeleteController(BaseCRUDController):
    serializer_class = FacilityCustomCreateUpdateSerializer

    def __init__(self, request: Request, facility_obj: Facility):
        super().__init__(request)
        self.facility_obj = facility_obj

    def patch(self, *args, **kwargs) -> Response:
        facility_obj = self.facility_obj
        old = self.serializer_class(facility_obj).data

        serializer = self.serializer_class(
            instance=facility_obj,
            data=self.request.data,
            context={"request": self.request},
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()

        new = serializer.data
        save_log(
            log_type=Log.LogType.FACILITY,
            method=Log.Method.PATCH,
            action=Log.Action.UPDATE,
            user=self.request.user.id,
            payload={
                "id": facility_obj.id,
                "values": make_payload_values_for_update(old, new),
            },
        )

        return self.get_response_object(facility_obj, context={"request": self.request})

    def delete(self, *args, **kwargs) -> Response:
        facility_obj = self.facility_obj
        old = self.serializer_class(facility_obj).data

        is_shaffof = facility_obj.is_shaffof
        if is_shaffof:
            raise ValidationError(
                message="Facility that is from shaffof can not be deleted"
            )

        if facility_obj.status in [
            Facility.FacilityStatusType.FINISHED,
            Facility.FacilityStatusType.CANCELLED,
        ]:
            raise ValidationError(
                message="Cannot delete facility with finished or cancelled status."
            )

        facility_obj.delete()

        save_log(
            log_type=Log.LogType.FACILITY,
            method=Log.Method.DELETE,
            action=Log.Action.DELETE,
            user=self.request.user.id,
            payload={"data": old},
        )

        return self.get_response_object(
            context={"request": self.request}, status_code=status.HTTP_204_NO_CONTENT
        )


class ConclutionReportPageController(BaseController):
    response_serializer_class = ConclutionReportPageSerializer

    def get_city_statistics(self, user, region_id):
        if user.role not in [
            User.UserRoles.SUPERADMIN,
            User.UserRoles.REPUBLIC_OPERATOR,
        ]:
            if str(region_id) != str(user.region_id):
                return []

        queryset = City.objects.filter(region_id=region_id)

        return queryset.annotate(
            facilities__region__name=F("name"),
            region_choices=F("region__region_choices"),
            total=Coalesce(Count("facilities_city__conclution_facility"), 0),
        )

    def get_region_statistics(self, user):
        if user.role in [User.UserRoles.SUPERADMIN, User.UserRoles.REPUBLIC_OPERATOR]:
            queryset = Region.objects.all()
        else:
            queryset = Region.objects.filter(id=user.region_id)

        return queryset.annotate(
            facilities__region__name=F("name"),
            facilities__region__region_choices=F("region_choices"),
            total=Coalesce(Count("facilities_region__conclution_facility"), 0),
        )

    def get_queryset(self):
        user = self.request.user
        region_id = self.request.query_params.get("region")

        if region_id:
            return self.get_city_statistics(user=user, region_id=region_id)

        return self.get_region_statistics(user=user)

    def _execute(self, *args, **kwargs):
        conclutions = self.get_queryset()
        return self.get_response(
            conclutions, many=True, context={"request": self.request}
        )


class ConclutionExcelReportPageController(BaseController):

    def get_city_statistics(self, user, region_id):
        if user.role not in [
            User.UserRoles.SUPERADMIN,
            User.UserRoles.REPUBLIC_OPERATOR,
        ]:
            if str(region_id) != str(user.region_id):
                return []

        queryset = City.objects.filter(region_id=region_id)

        return queryset.annotate(
            facilities__region__name=F("name"),
            region_choices=F("region__region_choices"),
            total=Coalesce(Count("facilities_city__conclution_facility"), 0),
        ).values("name", "total")

    def get_region_statistics(self, user):
        if user.role in [User.UserRoles.SUPERADMIN, User.UserRoles.REPUBLIC_OPERATOR]:
            queryset = Region.objects.all()
        else:
            queryset = Region.objects.filter(id=user.region_id)

        return queryset.annotate(
            facilities__region__name=F("name"),
            facilities__region__region_choices=F("region_choices"),
            total=Coalesce(Count("facilities_region__conclution_facility"), 0),
        ).values("name", "total")

    def get_queryset(self):
        user = self.request.user
        region_id = self.request.query_params.get("region")

        if region_id:
            return self.get_city_statistics(user=user, region_id=region_id)

        return self.get_region_statistics(user=user)

    def _execute(self, *args, **kwargs):
        conclutions = self.get_queryset()

        wb = Workbook()
        ws = wb.active
        ws.title = "Conclusion report"

        ws.append(["Name", "Total"])

        for conclution in conclutions:
            ws.append([conclution.get("name", "-"), conclution.get("total", 0)])

        output = BytesIO()
        wb.save(output)
        output.seek(0)

        response = HttpResponse(
            output.getvalue(),
            content_type="application/vnd.openxmlformats-"
            "officedocument.spreadsheetml.sheet",
        )
        response["Content-Disposition"] = (
            'attachment; filename="conclusion_report.xlsx"'
        )

        return response


class ApplicationResultController(BaseController):
    response_serializer_class = ApplicationStatusSerializer

    def get_city_statistics(self, user, region_id):
        if user.role not in [
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.SUPERADMIN,
        ]:
            if str(region_id) != str(user.region_id):
                return []

        city = City.objects.filter(region_id=region_id)

        registration_subquery = (
            Facility.objects.filter(
                city=OuterRef("pk"),
                facility_application_type=(
                    Facility.FacilityApplicationType.REGISTRATION
                ),
            )
            .values("city")
            .annotate(cnt=Count("id"))
            .values("cnt")
        )

        re_registration_subquery = (
            Facility.objects.filter(
                city=OuterRef("pk"),
                facility_application_type=(
                    Facility.FacilityApplicationType.RE_REGISTRATION
                ),
            )
            .values("city")
            .annotate(cnt=Count("id"))
            .values("cnt")
        )

        commissioning_subquery = (
            CommissioningApplication.objects.filter(city=OuterRef("pk"))
            .values("city")
            .annotate(cnt=Count("id"))
            .values("cnt")
        )

        city = city.annotate(
            registration=Coalesce(
                Subquery(registration_subquery, output_field=IntegerField()), 0
            ),
            re_registration=Coalesce(
                Subquery(re_registration_subquery, output_field=IntegerField()), 0
            ),
            commissioning=Coalesce(
                Subquery(commissioning_subquery, output_field=IntegerField()), 0
            ),
            region_choices=F("region__name"),
        )

        return city.annotate(
            total=F("registration") + F("re_registration") + F("commissioning")
        ).values(
            "name",
            "region_choices",
            "registration",
            "re_registration",
            "commissioning",
            "total",
        )

    def get_region_statistics(self, user):
        if user.role in [User.UserRoles.REPUBLIC_OPERATOR, User.UserRoles.SUPERADMIN]:
            regions = Region.objects.all()
        else:
            regions = Region.objects.filter(id=user.region_id)

        registration_subquery = (
            Facility.objects.filter(
                region=OuterRef("pk"),
                facility_application_type=(
                    Facility.FacilityApplicationType.REGISTRATION
                ),
            )
            .values("region")
            .annotate(cnt=Count("id"))
            .values("cnt")
        )

        re_registration_subquery = (
            Facility.objects.filter(
                region=OuterRef("pk"),
                facility_application_type=(
                    Facility.FacilityApplicationType.RE_REGISTRATION
                ),
            )
            .values("region")
            .annotate(cnt=Count("id"))
            .values("cnt")
        )

        commissioning_subquery = (
            CommissioningApplication.objects.filter(region=OuterRef("pk"))
            .values("region")
            .annotate(cnt=Count("id"))
            .values("cnt")
        )

        regions = regions.annotate(
            registration=Coalesce(
                Subquery(registration_subquery, output_field=IntegerField()), 0
            ),
            re_registration=Coalesce(
                Subquery(re_registration_subquery, output_field=IntegerField()), 0
            ),
            commissioning=Coalesce(
                Subquery(commissioning_subquery, output_field=IntegerField()), 0
            ),
        )

        return regions.annotate(
            total=F("registration") + F("re_registration") + F("commissioning")
        ).values(
            "name",
            "region_choices",
            "registration",
            "re_registration",
            "commissioning",
            "total",
        )

    def get_application_region_result(self, user, application_type):
        if user.role not in [
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.SUPERADMIN,
        ]:
            return []

        if application_type == "commissioning":

            all_statuses = (
                CommissioningApplication.CommissioningApplicationStatus.values
            )

            dynamic_annotations = {
                status.lower(): Count(
                    "commissioning_application_region",
                    filter=Q(commissioning_application_region__status=status),
                )
                for status in all_statuses
            }
            return (
                Region.objects.all()
                .annotate(
                    total=Count("commissioning_application_region"),
                    **dynamic_annotations,
                )
                .values("name", "region_choices", "total", *dynamic_annotations.keys())
            )

        elif application_type in ["registration", "re_registration"]:
            all_statuses = Facility.FacilityApplicationStatusType.values
            dynamic_annotations = {
                status.lower(): Count(
                    "facilities_region",
                    filter=Q(
                        facilities_region__application_status=status,
                        facilities_region__facility_application_type=application_type,
                    ),
                )
                for status in all_statuses
            }
            return (
                Region.objects.all()
                .annotate(
                    total=Count(
                        "facilities_region",
                        filter=Q(
                            facilities_region__facility_application_type=(
                                application_type
                            )
                        ),
                    ),
                    **dynamic_annotations,
                )
                .values("name", "region_choices", "total", *dynamic_annotations.keys())
            )

    def get_application_city_result(self, user, region_id, application_type):
        if user.role not in [
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.SUPERADMIN,
        ]:
            if str(region_id) != str(user.region_id):
                return []

        queryset = City.objects.filter(region_id=region_id)

        if application_type == "commissioning":

            all_statuses = (
                CommissioningApplication.CommissioningApplicationStatus.values
            )

            dynamic_annotations = {
                status.lower(): Count(
                    "commissioning_application_city",
                    filter=Q(commissioning_application_city__status=status),
                )
                for status in all_statuses
            }
            return queryset.annotate(
                region_choices=F("region__region_choices"),
                total=Count("commissioning_application_city"),
                **dynamic_annotations,
            ).values("name", "region_choices", "total", *dynamic_annotations.keys())

        elif application_type in ["registration", "re_registration"]:
            all_statuses = Facility.FacilityApplicationStatusType.values
            dynamic_annotations = {
                status.lower(): Count(
                    "facilities_city",
                    filter=Q(
                        facilities_city__application_status=status,
                        facilities_city__facility_application_type=application_type,
                    ),
                )
                for status in all_statuses
            }
            return queryset.annotate(
                region_choices=F("region__region_choices"),
                total=Count(
                    "facilities_city",
                    filter=Q(
                        facilities_city__facility_application_type=application_type
                    ),
                ),
                **dynamic_annotations,
            ).values("name", "region_choices", "total", *dynamic_annotations.keys())
        else:
            return []

    def get_queryset(self):
        user = self.request.user
        region_id = self.request.query_params.get("region")
        application_type = self.request.query_params.get("type")

        if application_type and region_id:
            return self.get_application_city_result(
                user=user, region_id=region_id, application_type=application_type
            )

        if application_type:
            return self.get_application_region_result(
                user=user, application_type=application_type
            )

        if region_id:
            return self.get_city_statistics(user=user, region_id=region_id)

        return self.get_region_statistics(user=user)

    def _execute(self, *args, **kwargs):
        applications = self.get_queryset()
        return self.get_response(
            applications, many=True, context={"request": self.request}
        )


class ApplicationResultExcelController(ApplicationResultController):

    def _execute(self, *args, **kwargs):
        data = self.get_queryset()
        application_type = self.request.query_params.get("type")

        wb = Workbook()
        ws = wb.active
        ws.title = "Applications Report"

        if application_type == "commissioning":
            ws.append(
                [
                    "Name",
                    "New",
                    "Assign Object",
                    "Sent To Organization",
                    "At Inspector",
                    "At Operator",
                    "Boss Reviewing",
                    "Permit Issued",
                    "Sent To Department",
                    "Inspection Rejected",
                    "Organization Rejected",
                    "Canceled",
                    "Total",
                ]
            )

            for item in data:
                ws.append(
                    [
                        item.get("name", "-"),
                        item.get("new", 0),
                        item.get("assign_object", 0),
                        item.get("sent_to_organizations", 0),
                        item.get("at_inspector", 0),
                        item.get("at_operator", 0),
                        item.get("boss_reviewing", 0),
                        item.get("permit_issued", 0),
                        item.get("sent_to_department", 0),
                        item.get("inspection_rejected", 0),
                        item.get("organization_rejected", 0),
                        item.get("canceled", 0),
                        item.get("com_total", 0),
                    ]
                )

        elif application_type in ["registration", "re_registration"]:
            ws.append(
                [
                    "Name",
                    "New",
                    "Inspector",
                    "Register",
                    "Accepted",
                    "Rejected",
                    "Cancelled",
                    "Inspector Director",
                    "Total",
                ]
            )

            for item in data:
                ws.append(
                    [
                        item.get("name", "-"),
                        item.get("new", 0),
                        item.get("inspector", 0),
                        item.get("register", 0),
                        item.get("accepted", 0),
                        item.get("rejected", 0),
                        item.get("cancelled", 0),
                        item.get("inspector_director", 0),
                        item.get("re_total", 0),
                    ]
                )

        else:
            ws.append(
                [
                    "Name",
                    "Registration",
                    "Re-registration",
                    "Commissioning",
                    "Total",
                ]
            )

            for item in data:
                ws.append(
                    [
                        item.get("name", "-"),
                        item.get("registration", 0),
                        item.get("re_registration", 0),
                        item.get("commissioning", 0),
                        item.get("total", 0),
                    ]
                )

        output = BytesIO()
        wb.save(output)
        output.seek(0)

        response = HttpResponse(
            output.getvalue(),
            content_type="application/vnd.openxmlformats-"
            "officedocument.spreadsheetml.sheet",
        )
        response["Content-Disposition"] = (
            'attachment; filename="applications_report.xlsx"'
        )

        return response


class FacilityRegionCountReportPageController(BaseController):
    response_serializer_class = FacilityStatusSerializer

    def get_facility(self, user):
        if user.role in [User.UserRoles.SUPERADMIN, User.UserRoles.REPUBLIC_OPERATOR]:
            queryset = Region.objects.all()
        else:
            queryset = Region.objects.filter(id=user.region_id)

        return queryset.annotate(
            facility_count=Coalesce(
                Count(
                    "facilities_region",
                    filter=Q(
                        facilities_region__facility_application_type=(
                            Facility.FacilityApplicationType.FACILITY
                        )
                    ),
                ),
                0,
            )
        ).values("name", "region_choices", "facility_count")

    def get_region_facility(self, user, region_id):
        if user.role not in [
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.SUPERADMIN,
        ]:
            if str(region_id) != str(user.region_id):
                return []

        queryset = City.objects.filter(region_id=region_id)

        return queryset.annotate(
            facility_count=Coalesce(
                Count(
                    "facilities_city",
                    filter=Q(
                        facilities_city__facility_application_type=(
                            Facility.FacilityApplicationType.FACILITY
                        )
                    ),
                ),
                0,
            )
        ).values("name", "facility_count")

    def get_queryset(self):
        user = self.request.user
        region_id = self.request.query_params.get("region")

        if region_id:
            return self.get_region_facility(user, region_id)
        return self.get_facility(user)

    def _execute(self, *args, **kwargs):
        facilities = self.get_queryset()
        return self.get_response(
            facilities, many=True, context={"request": self.request}
        )


class FacilityRegionCountReportPageExcelController(
    FacilityRegionCountReportPageController
):
    def _execute(self, *args, **kwargs):
        data = list(self.get_queryset())
        region_id = self.request.query_params.get("region")

        wb = Workbook()
        ws = wb.active
        ws.title = "Facilities Report"

        if region_id:
            ws.append(["City", "Facility Count"])
            for item in data:
                ws.append(
                    [
                        item.get("name", "-"),
                        item.get("facility_count", 0),
                    ]
                )
            filename = f"region_{region_id}_facility_report.xlsx"
        else:
            ws.append(["Region", "Facility Count"])
            for item in data:
                ws.append(
                    [
                        item.get("name", "-"),
                        item.get("facility_count", 0),
                    ]
                )
            filename = "facility_report_by_region.xlsx"

        output = BytesIO()
        wb.save(output)
        output.seek(0)

        response = HttpResponse(
            output.getvalue(),
            content_type="application/vnd.openxmlformats-"
            "officedocument.spreadsheetml.sheet",
        )
        response["Content-Disposition"] = f'attachment; filename="{filename}"'
        return response


class FacilityViolationsCountReportPageController(BaseController):
    response_serializer_class = FacilityStatusSerializer

    def get_city_facilty(self, user, city_id):
        if user.role not in [
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.SUPERADMIN,
        ]:
            if str(city_id) != str(user.city_id):
                return []

        queryset = City.objects.filter(
            id=city_id,
            facilities_city__facility_application_type=(
                Facility.FacilityApplicationType.FACILITY
            ),
        )

        return queryset.annotate(
            facility=F("facilities_city__name"),
            facility_id=F("facilities_city__id"),
            violation=Coalesce(
                Count(
                    "facilities_city__facility_operator_violation",
                ),
                0,
            ),
            ai_violation=Coalesce(
                Count(
                    "facilities_city__facility_violation",
                ),
                0,
            ),
            camera=Coalesce(Count("facilities_city__cameras"), 0),
        ).values("facility", "facility_id", "violation", "ai_violation", "camera")

    def get_region_facility(self, user, region_id):
        if user.role not in [
            User.UserRoles.REPUBLIC_OPERATOR,
            User.UserRoles.SUPERADMIN,
        ]:
            if str(region_id) != str(user.region_id):
                return []

        queryset = Region.objects.filter(
            id=region_id,
            facilities_region__facility_application_type=(
                Facility.FacilityApplicationType.FACILITY
            ),
        )

        return queryset.annotate(
            facility=F("facilities_region__name"),
            facility_id=F("facilities_region__id"),
            violation=Coalesce(
                Count(
                    "facilities_region__facility_operator_violation",
                ),
                0,
            ),
            ai_violation=Coalesce(
                Count(
                    "facilities_region__facility_violation",
                ),
                0,
            ),
            camera=Coalesce(Count("facilities_region__cameras"), 0),
        ).values("facility", "facility_id", "violation", "ai_violation", "camera")

    def get_all_facility(self, user):
        if user.role in [User.UserRoles.REPUBLIC_OPERATOR, User.UserRoles.SUPERADMIN]:
            queryset = Facility.objects.filter(
                facility_application_type=Facility.FacilityApplicationType.FACILITY
            )
        else:
            queryset = Facility.objects.filter(
                region_id=user.region_id,
                facility_application_type=Facility.FacilityApplicationType.FACILITY,
            )

        return queryset.annotate(
            facility=F("name"),
            facility_id=F("id"),
            violation=Coalesce(
                Count(
                    "facility_operator_violation",
                ),
                0,
            ),
            ai_violation=Coalesce(
                Count(
                    "facility_violation",
                ),
                0,
            ),
            camera=Coalesce(
                Count(
                    "cameras",
                ),
                0,
            ),
        ).values("facility_id", "facility", "violation", "ai_violation", "camera")

    def get_queryset(self):
        user = self.request.user
        region_id = self.request.query_params.get("region")
        city_id = self.request.query_params.get("city")

        if city_id:
            return self.get_city_facilty(user, city_id)
        if region_id:
            return self.get_region_facility(user, region_id)
        return self.get_all_facility(user)

    def _execute(self, *args, **kwargs):
        facilities = self.get_queryset()
        return self.get_paginated_response(
            facilities, context={"request": self.request}
        )


class FacilityViolationsCountReportPageExcelController(
    FacilityViolationsCountReportPageController
):
    def _execute(self, *args, **kwargs):
        data = list(self.get_queryset())
        region_id = self.request.query_params.get("region")
        city_id = self.request.query_params.get("city")

        wb = Workbook()
        ws = wb.active
        ws.title = "Facilities Report"

        ws.append(
            [
                "Facility",
                "Facility ID",
                "Operator Violations",
                "AI Violations",
                "Cameras",
            ]
        )

        for item in data:
            ws.append(
                [
                    item.get("facility", "-"),
                    item.get("facility_id", "-"),
                    item.get("violation", 0),
                    item.get("ai_violation", 0),
                    item.get("camera", 0),
                ]
            )

        if city_id:
            filename = f"city_{city_id}_facilities_report.xlsx"
        elif region_id:
            filename = f"region_{region_id}_facilities_report.xlsx"
        else:
            filename = "all_facilities_report.xlsx"

        output = BytesIO()
        wb.save(output)
        output.seek(0)

        response = HttpResponse(
            output.getvalue(),
            content_type="application/vnd.openxmlformats-"
            "officedocument.spreadsheetml.sheet",
        )
        response["Content-Disposition"] = f'attachment; filename="{filename}"'

        return response


class FacilityCameraVPNStreamController(BaseCRUDController):
    response_serializer_class = FacilityCameraVPNStreamSerializer

    def __init__(self, request: Request, facility_obj: Facility):
        super().__init__(request)
        self.facility_obj = facility_obj

    def _execute(self, *args, **kwargs):
        urls = list(
            CameraVPNUrl.objects.filter(
                camera_vpn__facility=self.facility_obj,
                camera_vpn__is_active=True,
            ).values_list("url", flat=True)
        )
        vpn_response = requests.post(
            f"http://{os.environ.get("VPN_IP")}:8000/streams",
            json=urls,
        )

        if vpn_response.status_code != 200:
            raise VPNServiceUnavailableException("VPN service unavailable")

        streams = vpn_response.json()

        return self.get_response_object(streams, context={"request": self.request})

