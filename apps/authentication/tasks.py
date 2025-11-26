import os
from django.db import transaction
from celery import shared_task
import requests

from apps.authentication.api.v1.serializers.user import InspectorSyncSerializer
from apps.authentication.models import UserAdditionalInformation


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
    for (item, _pinfl) in zip(data, range(10000000000000, 10000000000000 + len(data))):
        if not item:
            continue

        if item.get("organization_name") is None or "":
            item["organization_name"] = "Kiritilmagan"

        # if item.get("pinfl") is None or "":
        #     item["pinfl"] = _pinfl

        item["pinfl"] = str(item.get("pinfl"))[:14]
        item["phone"] = str(item.get("phone", "kiritilmagan"))[:14]
        item["region"] = {'id': 2, 'name_uz': 'Toshkent viloyati', 'name_ru': 'Ташкентская область',
                          'soato': 1727, 'region_code': '10'} if item.get("region") is None else item.get("region")


        serializer = InspectorSyncSerializer(data=item)

        if not serializer.is_valid():
            print(item.get("id"))
            print(item)
            print(serializer.errors)
            continue

        with transaction.atomic():
            pinfl = serializer.validated_data.get("pinfl")

            instance = existing_users.get(pinfl)

            if instance:
                serializer.update(instance, serializer.validated_data)
            else:
                serializer.create(serializer.validated_data)

    return "Done"
