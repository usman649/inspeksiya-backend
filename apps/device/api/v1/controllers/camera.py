from os import name
from urllib.request import Request

from rest_framework import status
from rest_framework.response import Response

from apps.authentication.models import User
from apps.core.controllers import BaseCRUDController, BaseController
from apps.core.exceptions import (
    CameraVPNAlreadyAssignedToFacility,
    CameraVPNAlreadyExists,
    ObjectNotFoundException,
    VPNServicePrivateKeyNotFoundException,
    VPNServiceUnavailableException,
    VPNServiceCouldNotGenerateException,
)
from apps.core.models import Log
from apps.core.utils import save_log, make_payload_values_for_update
from apps.device.api.v1.serializers.camera import (
    CameraResponseSerializer,
    CameraCreateUpdateSerializer,
    CameraVPNListSerializer,
    CameraVPNCreateSerializer,
    CameraVPNSerializer,
    CameraVPNUpdateSerializer,
    CameraVPNDetailSerializer,
    CameraVPNUrlIntegrationSerializer,
    CameraVPNUrlListSerializer,
    CameraVPNStatisticsSerializer,
    CameraAndCameraVPNStatisticsSerializer,
    CameraVPNOperatorCreateSerializer, CameraVPNUrlActiveSerializer,
)
from apps.device.models import Camera, CameraVPN, CameraVPNOperator, CameraVPNPeer, CameraVPNUrl
from apps.device.api.v1.filters.device_filter import CameraFilter
from apps.device.api.v1.filters.camera import CameraVPNFilter
import requests
import os
from apps.object.models import Facility, Region, City
from django.db import transaction, IntegrityError
from django.db.models import Count, Sum, Q, F
from django.db.models.functions import Coalesce
from django.core.cache import cache



class CameraCreateListController(BaseCRUDController):
    response_serializer_class = CameraResponseSerializer
    serializer_class = CameraCreateUpdateSerializer

    def post(self, *args, **kwargs) -> Response:
        serializer = self.serializer_class(data=self.request.data)
        serializer.is_valid(raise_exception=True)
        camera = serializer.save()

        payload = {"data": serializer.data}
        save_log(
            user=self.request.user.id,
            log_type=Log.LogType.FACILITY_CAMERA,
            method=Log.Method.POST,
            action=Log.Action.ADD,
            payload=payload,
        )

        return self.get_response_object(
            camera,
            status_code=status.HTTP_201_CREATED,
            context={"request": self.request},
        )

    def get_queryset(self):
        if self.request.user.get_role() in [
            User.UserRoles.SUPERADMIN,
            User.UserRoles.REPUBLIC_OPERATOR,
        ]:
            return Camera.objects.filter(is_active=True)
        return Camera.objects.filter(
            facility__region=self.request.user.region, is_active=True
        )

    def get(self, *args, **kwargs) -> Response:
        cameras = CameraFilter(
            self.request.query_params, queryset=self.get_queryset()
        ).qs
        return self.get_paginated_response(cameras, context={"request": self.request})


class CameraUpdateDetailDeleteController(BaseCRUDController):
    response_serializer_class = CameraResponseSerializer
    serializer_class = CameraCreateUpdateSerializer

    def __init__(self, request: Request, camera_obj: Camera):
        super().__init__(request)
        self.camera_obj = camera_obj

    def patch(self, *args, **kwargs):
        old = self.serializer_class(self.camera_obj).data
        serializer = self.serializer_class(
            data=self.request.data, instance=self.camera_obj, partial=True
        )
        serializer.is_valid(raise_exception=True)
        camera_obj = serializer.save()

        new = serializer.data
        payload = {
            "id": camera_obj.id,
            "values": make_payload_values_for_update(old, new),
        }
        save_log(
            user=self.request.user.id,
            log_type=Log.LogType.FACILITY_CAMERA,
            method=Log.Method.PATCH,
            action=Log.Action.UPDATE,
            payload=payload,
        )

        return self.get_response_object(camera_obj, context={"request": self.request})

    def get(self, *args, **kwargs) -> Response:
        return self.get_response_object(
            self.camera_obj, context={"request": self.request}
        )

    def delete(self, *args, **kwargs) -> Response:
        data = self.serializer_class(self.camera_obj).data
        self.camera_obj.delete()

        payload = {"data": data}
        save_log(
            user=self.request.user.id,
            log_type=Log.LogType.FACILITY_CAMERA,
            method=Log.Method.DELETE,
            action=Log.Action.DELETE,
            payload=payload,
        )

        return self.get_response_object(
            context={"request": self.request}, status_code=status.HTTP_204_NO_CONTENT
        )


class CameraVPNListController(BaseController):
    response_serializer_class = CameraVPNListSerializer

    def get_queryset(self):
        if self.request.user.get_role() in [
            User.UserRoles.SUPERADMIN,
            User.UserRoles.REPUBLIC_OPERATOR,
        ]:
            return CameraVPN.objects.filter(is_active=True)
        return CameraVPN.objects.filter(
            facility__region=self.request.user.region, is_active=True
        )

    def _execute(self, *args, **kwargs) -> Response:
        cameras_vpn = CameraVPNFilter(
            self.request.query_params, queryset=self.get_queryset()
        ).qs
        return self.get_paginated_response(
            cameras_vpn, context={"request": self.request}
        )


class CameraVPNCreateController(BaseController):
    response_serializer_class = CameraVPNSerializer
    serializer_class = CameraVPNCreateSerializer

    def get_next_address(self, region_id: int) -> str:
        prefix = f"12.{region_id}."

        last_camera = (
            CameraVPN.objects.select_for_update()
            .filter(address__startswith=prefix)
            .order_by("-id")
            .first()
        )

        if not last_camera:
            return f"12.{region_id}.0.1/32"

        ip_part = last_camera.address.split("/")[0]
        _, _, x, y = ip_part.split(".")
        x, y = int(x), int(y)

        y += 1
        if y > 255:
            y = 1
            x += 1

        return f"12.{region_id}.{x}.{y}/32"

    def get_or_create_peer(self) -> CameraVPNPeer:
        peer, _ = CameraVPNPeer.objects.get_or_create(
            publik_key=os.environ.get("PEER_PUBLIC_KEY"),
            allowed_ip=os.environ.get("PEER_ALLOWED_IP"),
            endpoint=os.environ.get("PEER_ENDPOINT"),
            defaults={
                "persistent_keep_alive": os.environ.get("PEER_PERSISTENT_KEEPALIVE")
            },
        )
        return peer

    @transaction.atomic
    def _execute(self, *args, **kwargs) -> Response:
        request = self.request

        facility = Facility.objects.filter(id=request.data.get("facility")).first()
        if not facility:
            raise ObjectNotFoundException("Facility not found")
        camera_vpn = CameraVPN.objects.filter(facility=facility).first()
        if camera_vpn:
            raise CameraVPNAlreadyExists("CameraVPN already exists", 
                                         errors={
                                             "id": camera_vpn.id, 
                                             "facility": facility.name or facility.object_name
                                             })
        region_id = facility.region_id

        peer = self.get_or_create_peer()
        data = request.data.copy()
        serializer = self.serializer_class(data=data, context={"request": request})
        serializer.is_valid(raise_exception=True)

        max_attempts = 20
        for _ in range(max_attempts):
            try:
                with transaction.atomic():
                    address = self.get_next_address(region_id)
                    camera_vpn = serializer.save(
                        user=request.user,
                        address=address,
                        camera_vpn_peer=peer,
                        private_key="TEMP",
                    )
                    break
            except IntegrityError:
                continue
        else:
            raise VPNServiceCouldNotGenerateException(
                "Could not generate a unique IP address after several attempts"
            )

        vpn_response = requests.post(
            f"http://{os.environ.get("VPN_IP")}:8000/generate-key/",
            json={"client_ip": camera_vpn.address},
        )

        if vpn_response.status_code != 200:
            camera_vpn.delete()
            raise VPNServiceUnavailableException("VPN service unavailable")

        private_key = vpn_response.json().get("private_key")
        if not private_key:
            camera_vpn.delete()
            raise VPNServicePrivateKeyNotFoundException(
                "Private key not returned from VPN service"
            )

        camera_vpn.private_key = private_key
        camera_vpn.save(update_fields=["private_key"])
        save_log(
            log_type=Log.LogType.FACILITY_CAMERA,
            method=Log.Method.POST,
            action=Log.Action.ADD,
            payload={
                "data": {
                    "id": camera_vpn.id,
                    "user": camera_vpn.user.id,
                    "facility": camera_vpn.facility.id,
                }
            },
            user=self.request.user.id
        )

        response = {
            "id": camera_vpn.id,
            "private_key": private_key,
            "address": camera_vpn.address,
            "public_key": peer.publik_key,
            "allowed_ip": peer.allowed_ip,
            "endpoint": peer.endpoint,
            "persistent_keep_alive": peer.persistent_keep_alive,
        }

        return self.get_response_object(
            response,
            status_code=status.HTTP_201_CREATED,
            context={"request": request},
        )


class CameraVPNUpdateDetailController(BaseCRUDController):
    response_serializer_class = CameraVPNDetailSerializer
    serializer_class = CameraVPNUpdateSerializer

    def __init__(self, request: Request, camera_vpn_obj: CameraVPN):
        super().__init__(request)
        self.camera_vpn_obj = camera_vpn_obj

    def get(self, *args, **kwargs):
        return self.get_response_object(
            self.camera_vpn_obj, context={"request": self.request}
        )
    
    def patch(self, *args, **kwargs):
        serializer = self.serializer_class(
            data=self.request.data, instance=self.camera_vpn_obj, partial=True
        )
        serializer.is_valid(raise_exception=True)
        facility = serializer.validated_data.get("facility")

        qs = CameraVPN.objects.filter(facility=facility)

        if serializer.instance:
            qs = qs.exclude(id=serializer.instance.id)

        camera_vpn = qs.first()
        existing_facility = Facility.objects.filter(id=facility.id).first()

        if camera_vpn:
            raise CameraVPNAlreadyAssignedToFacility(
                "Camera VPN already assigned to facility",
                errors={
                    "id": camera_vpn.id,
                    "facility": existing_facility.name or existing_facility.object_name,
                },
            )
        camera_vpn_obj = serializer.save()
        return self.get_response_object(
            camera_vpn_obj, context={"request": self.request}
        )


class CameraVPNUrlCreateController(BaseController):
    response_serializer_class = CameraVPNUrlListSerializer
    serializer_class = CameraVPNUrlListSerializer

    def _execute(self, *args, **kwargs) -> Response:
        serializer = self.serializer_class(data=self.request.data)
        serializer.is_valid(raise_exception=True)
        camera_vpn_url = serializer.save()

        return self.get_response_object(
            camera_vpn_url,
            status_code=status.HTTP_201_CREATED,
            context={"request": self.request},
        )


class CameraVPNUrlUpdateController(BaseCRUDController):
    response_serializer_class = CameraVPNUrlListSerializer
    serializer_class = CameraVPNUrlListSerializer

    def __init__(self, request: Request, camera_vpn_url_obj: CameraVPNUrl):
        super().__init__(request)
        self.camera_vpn_url_obj = camera_vpn_url_obj

    def patch(self, *args, **kwargs):
        serializer = self.serializer_class(
            data=self.request.data, instance=self.camera_vpn_url_obj, partial=True
        )
        serializer.is_valid(raise_exception=True)
        camera_vpn_url_obj = serializer.save()
        return self.get_response_object(
            camera_vpn_url_obj, context={"request": self.request}
        )

class CameraVPNUrlDeleteController(BaseController):

    def __init__(self, request: Request, camera_obj: CameraVPNUrl):
        super().__init__(request)
        self.camera_obj = camera_obj

    def _execute(self, *args, **kwargs):

        self.camera_obj.delete()

        return self.get_response_object(
            context={"request": self.request}, status_code=status.HTTP_204_NO_CONTENT
        )

class CameraVPNStatisticsController(BaseController):
    response_serializer_class = CameraVPNStatisticsSerializer

    def get_queryset(self):
        user = self.request.user

        if user.role in [User.UserRoles.REPUBLIC_OPERATOR, User.UserRoles.SUPERADMIN]:
            cameras = CameraVPN.objects.filter(is_active=True)
        else:
            cameras = CameraVPN.objects.filter(
                facility__region=user.region,
                is_active=True,
            )

        return list(
            CameraVPNUrl.objects
            .filter(camera_vpn__in=cameras)
            .values("camera_vpn_type")
            .annotate(count=Count("id"))
        )

    def _execute(self, *args, **kwargs):
        queryset = self.get_queryset()
        total = sum(item['count'] for item in queryset)

        return self.get_response_object(
            obj={
                "camera_vpn_total": total,
                "data": queryset
            },
            context={"request": self.request}
        )
    

class CameraAndCameraVPNStatisticsController(BaseController):
    response_serializer_class = CameraAndCameraVPNStatisticsSerializer

    def _execute(self, *args, **kwargs):
        user = self.request.user
        if user.role in [User.UserRoles.REPUBLIC_OPERATOR, User.UserRoles.SUPERADMIN]:
            camera_qs = Camera.objects.filter(is_active=True)
            vpn_qs = CameraVPN.objects.filter(is_active=True)
        else:
            camera_qs = Camera.objects.filter(
                is_active=True,
                facility__region=user.region
            )
            vpn_qs = CameraVPN.objects.filter(
                is_active=True,
                facility__region=user.region
            )

        total_camera_channels = camera_qs.aggregate(
            total_channels=Coalesce(Sum('channel'), 0)
        )['total_channels']

        total_vpn_urls = CameraVPNUrl.objects.filter(
            camera_vpn__in=vpn_qs
        ).count()

        total = total_camera_channels + total_vpn_urls

        return self.get_response_object(obj={"total": total}, context={"request": self.request})


class CameraVPNUrlListController(BaseController):
    response_serializer_class = CameraVPNUrlIntegrationSerializer
    
    def _execute(self, *args, **kwargs):
        camera_vpn_urls = CameraVPNUrl.objects.all()
        return self.get_response(camera_vpn_urls, many=True, context={"request": self.request})
    

class CameraVPNOperatorCreateController(BaseController):
    response_serializer_class = CameraVPNSerializer

    def get_next_address(self):
        prefix = f"12.0."

        last_camera = (
            CameraVPNOperator.objects
            .filter(address__startswith=prefix)
            .order_by("-id")
            .first()
        )

        if not last_camera:
            return f"12.0.0.10/32"

        ip_part = last_camera.address.split("/")[0]
        _, _, x, y = ip_part.split(".")
        x, y = int(x), int(y)

        y += 1
        if y > 255:
            y = 1
            x += 1

        return f"12.0.{x}.{y}/32"

    def get_or_create_peer(self):
        peer, _ = CameraVPNPeer.objects.get_or_create(
            publik_key=os.environ.get("PEER_PUBLIC_KEY"),
            allowed_ip=os.environ.get("PEER_ALLOWED_IP"),
            endpoint=os.environ.get("PEER_ENDPOINT"),
            defaults={
                "persistent_keep_alive": os.environ.get("PEER_PERSISTENT_KEEPALIVE")
            },
        )
        return peer

    def _execute(self, *args, **kwargs):
        request = self.request
        user = request.user
        peer = self.get_or_create_peer()
        old_camera_vpn_operator = CameraVPNOperator.objects.filter(user=user).first()

        if old_camera_vpn_operator:
            response = {
                "id": old_camera_vpn_operator.id,
                "private_key": old_camera_vpn_operator.private_key,
                "address": old_camera_vpn_operator.address,
                "public_key": peer.publik_key,
                "allowed_ip": peer.allowed_ip,
                "endpoint": peer.endpoint,
                "persistent_keep_alive": peer.persistent_keep_alive,
            }
            return self.get_response_object(
                response,
                status_code=status.HTTP_200_OK,
                context={"request": request},
            )
        
        serializer = CameraVPNOperatorCreateSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)

        max_attempts = 20
        for _ in range(max_attempts):
            try:
                address = self.get_next_address()
                camera_vpn_operator = serializer.save(
                    user=user,
                    address=address,
                    camera_vpn_peer=peer,
                    private_key="TEMP",
                )
                break
            except IntegrityError:
                continue
        else:
            raise VPNServiceCouldNotGenerateException(
                "Could not generate a unique IP address after several attempts"
            )

        vpn_response = requests.post(
            f"http://{os.environ.get("VPN_IP")}:8000/generate-key/",
            json={"client_ip": camera_vpn_operator.address},
        )

        if vpn_response.status_code != 200:
            camera_vpn_operator.delete()
            raise VPNServiceUnavailableException("VPN service unavailable")

        private_key = vpn_response.json().get("private_key")
        if not private_key:
            camera_vpn_operator.delete()
            raise VPNServicePrivateKeyNotFoundException(
                "Private key not returned from VPN service"
            )

        camera_vpn_operator.private_key = private_key
        camera_vpn_operator.save(update_fields=["private_key"])

        response = {
            "id": camera_vpn_operator.id,
            "private_key": private_key,
            "address": camera_vpn_operator.address,
            "public_key": peer.publik_key,
            "allowed_ip": peer.allowed_ip,
            "endpoint": peer.endpoint,
            "persistent_keep_alive": peer.persistent_keep_alive,
        }

        return self.get_response_object(
            response,
            status_code=status.HTTP_201_CREATED,
            context={"request": request},
        )


class CameraVPNUrlActiveController(BaseController):
    serializer_class = CameraVPNUrlIntegrationSerializer
    response_serializer_class = CameraVPNUrlActiveSerializer

    def _execute(self, *args, **kwargs):
        
        user = self.request.user
        if user.role in [User.UserRoles.SUPERADMIN, User.UserRoles.REPUBLIC_OPERATOR]:
            camera_vpn_urls = CameraVPNUrl.objects.all()
            key = "vpn_camera_statistics"
        else:
            camera_vpn_urls = CameraVPNUrl.objects.filter(
                camera_vpn__facility__region=user.region
            )
            key = f"vpn_camera_statistics_{user.region}"

        serializer = self.serializer_class(camera_vpn_urls, many=True, context={"request": self.request})
        vpn_response = requests.post(
            f"http://{os.environ.get("VPN_IP")}:8000/check-cameras",
            json={"cameras": serializer.data},
        )

        if vpn_response.status_code != 200:
            raise VPNServiceUnavailableException("VPN service unavailable")

        cache.set(key, vpn_response.json(), 3*60)

        return self.get_response(vpn_response.json())


class CameraVpnUrlStatisticController(BaseController):


    def _execute(self, *args, **kwargs):
        user = self.request.user
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')

        if user.role in [User.UserRoles.SUPERADMIN, User.UserRoles.REPUBLIC_OPERATOR]:
            filters = Q(facilities_region__cameras_vpn_facility__is_active=True)
            if start_date and end_date:
                filters &= Q(
                    facilities_region__cameras_vpn_facility__camera_vpn_urls__created_at__range=[start_date, end_date])

            results = (
                Region.objects.annotate(
                    vpn_url_count=Coalesce(
                        Count(
                            "facilities_region__cameras_vpn_facility__camera_vpn_urls",
                            filter=filters,
                            distinct=True
                        ),
                        0
                    )
                )
                .values('region_choices', vpn_url_count=F("vpn_url_count"))            )
        else:
            filters = Q(facilities_city__cameras_vpn_facility__is_active=True)
            if start_date and end_date:
                filters &= Q(
                    facilities_city__cameras_vpn_facility__camera_vpn_urls__created_at__range=[start_date, end_date])

            results = (
                City.objects.filter(region_id=user.region.id).annotate(
                    vpn_url_count=Coalesce(
                        Count(
                            "facilities_city__cameras_vpn_facility__camera_vpn_urls",
                            filter=filters,
                            distinct=True
                        ),
                        0
                    )
                )
                .values(region_choices=F("name"), vpn_url_count=F("vpn_url_count"))
            )

        return Response(results, status=status.HTTP_200_OK)