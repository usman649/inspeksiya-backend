from apps.core.controllers import BaseController, BaseCRUDController
from apps.device.models import Tablet, TabletData
from rest_framework import status
from apps.device.api.v1.serializers.tablet import (
    TabletListSerializer,
    TabletCreateUpdateSerializer,
    TabletDataListCreateSerializer,
)


class TabletCreateUpdateController(BaseController):
    response_serializer_class = TabletListSerializer
    serializer_class = TabletCreateUpdateSerializer

    def _execute(self, *args, **kwargs):
        serializer = self.serializer_class(
            data=self.request.data, context={"request": self.request}
        )
        serializer.is_valid(raise_exception=True)

        instance, created = Tablet.objects.update_or_create(
            inspector=serializer.validated_data.get("inspector"),
            defaults={
                "name": serializer.validated_data.get("name"),
                "device_no": serializer.validated_data.get("device_no"),
                "tablet_type": serializer.validated_data.get("tablet_type"),
                "given_at": serializer.validated_data.get("given_at"),
            },
        )
        return self.get_response_object(
            instance,
            context={"request": self.request},
            status_code=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )


class TabletDataListController(BaseController):
    response_serializer_class = TabletDataListCreateSerializer
    serializer_class = TabletDataListCreateSerializer

    def _execute(self, *args, **kwargs):
        tablet_datas = TabletData.objects.all()
        return self.get_paginated_response(
            tablet_datas, context={"request": self.request}
        )


class TabletDataCreateController(BaseCRUDController):
    response_serializer_class = TabletDataListCreateSerializer
    serializer_class = TabletDataListCreateSerializer

    def post(self, *args, **kwargs):
        serializer = self.serializer_class(data=self.request.data)
        serializer.is_valid(raise_exception=True)
        tablet_data = serializer.save()
        return self.get_response_object(
            tablet_data,
            status_code=status.HTTP_201_CREATED,
            context={"request": self.request},
        )
