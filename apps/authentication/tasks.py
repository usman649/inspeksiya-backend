import os
from django.db import transaction
from celery import shared_task
import requests

from apps.authentication.api.v1.serializers.user import InspectorSyncSerializer
from apps.authentication.models import UserAdditionalInformation
from apps.core.utils import save_log, make_payload_values_for_update
from apps.core.models import Log


@shared_task(bind=True)
def get_inspectors(self, *args, **kwargs):
    response = requests.post(
        url=f"{os.getenv('SHAFFOF_BASE_URL')}api/v1/request/gasn-get-inspectors",
        params={"per_page": 1000},
        auth=(os.getenv("SHAFFOF_API_LOGIN"), os.getenv("SHAFFOF_API_PASSWORD")),
        timeout=30,
    )
    if response.status_code != 200:
        return f"API Error: {response.status_code}"

    data = response.json().get("data", [])
    existing_users = {
        ua.pinfl: ua
        for ua in UserAdditionalInformation.objects.select_related("user").all()
    }

    payload_data = []
    for item, _pinfl in zip(data, range(10000000000000, 10000000000000 + len(data))):
        if not item:
            continue

        if len(str(item.get("pinfl"))) > 14:
            save_log(
                log_type=Log.LogType.USER,
                method=Log.Method.ERROR,
                action=Log.Action.INTEGRATION_ERROR,
                integration_name="Shaffof",
                payload={"data": item},
            )
            continue

        if item.get("organization_name") is None or "":
            item["organization_name"] = "Kiritilmagan"

        # if item.get("pinfl") is None or "":
        #     item["pinfl"] = _pinfl

        item["pinfl"] = str(item.get("pinfl"))[:14]
        item["phone"] = str(item.get("phone", "kiritilmagan"))[:14]
        item["region"] = (
            {
                "id": 2,
                "name_uz": "Toshkent viloyati",
                "name_ru": "Ташкентская область",
                "soato": 1727,
                "region_code": "10",
            }
            if item.get("region") is None
            else item.get("region")
        )

        serializer = InspectorSyncSerializer(data=item)

        if not serializer.is_valid():
            continue

        with transaction.atomic():
            pinfl = serializer.validated_data.get("pinfl")

            instance = existing_users.get(pinfl)

            if instance:
                old = {
                    "full_name": instance.user.full_name,
                    "phone_number": instance.user.phone_number,
                    "region": instance.user.region.id if instance.user.region else None,
                    "city": instance.user.city.id if instance.user.city else None,
                    "organization_name": instance.organization_name,
                    "shaffof_id": instance.shaffof_id,
                    "pinfl": instance.pinfl,
                }
                created_serializer = serializer.update(
                    instance, serializer.validated_data
                )
                new = {
                    "full_name": created_serializer.user.full_name,
                    "phone_number": created_serializer.user.phone_number,
                    "region": (
                        created_serializer.user.region.id
                        if created_serializer.user.region
                        else None
                    ),
                    "city": (
                        created_serializer.user.city.id
                        if created_serializer.user.city
                        else None
                    ),
                    "organization_name": created_serializer.organization_name,
                    "shaffof_id": created_serializer.shaffof_id,
                    "pinfl": created_serializer.pinfl,
                }
                save_log(
                    log_type=Log.LogType.USER,
                    method=Log.Method.PATCH,
                    action=Log.Action.INTEGRATION,
                    integration_name="Shaffof",
                    payload={
                        "id": instance.user.id,
                        "values": make_payload_values_for_update(old=old, new=new),
                    },
                )

            else:
                created_instance = serializer.create(serializer.validated_data)

                log_data = {
                    "shaffof_id": serializer.validated_data.get("id"),
                    "id": created_instance.user.id,
                    "username": created_instance.user.username,
                    "full_name": created_instance.user.full_name,
                    "phone_number": created_instance.user.phone_number,
                    "region_id": (
                        created_instance.user.region.id
                        if created_instance.user.region
                        else None
                    ),
                    "region_name": (
                        created_instance.user.region.name
                        if created_instance.user.region
                        else None
                    ),
                    "organization_name": created_instance.organization_name,
                    "pinfl": created_instance.pinfl,
                }
                payload_data.append(log_data)

    if payload_data:
        save_log(
            log_type=Log.LogType.USER,
            method=Log.Method.POST,
            action=Log.Action.INTEGRATION,
            integration_name="Shaffof",
            payload={"data": payload_data},
        )

    return "Done"
