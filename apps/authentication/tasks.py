from apps.authentication.models import User, UserAdditionalInformation
from apps.object.models import Region
import requests
import os
from celery import shared_task
from dotenv import load_dotenv

load_dotenv()


@shared_task(bind=True)
def get_inspectors(self, *args, **kwargs):
    response = requests.post(
        url=(
            f"{os.getenv('SHAFFOF_BASE_URL')}"
            f"api/v1/"
            f"request/"
            f"gasn-get-inspectors?per_page=1000"
        ),
        auth=(
            f"{os.getenv('SHAFFOF_API_LOGIN')}",
            f"{os.getenv('SHAFFOF_API_PASSWORD')}",
        ),
    )

    if response.status_code != 200:
        return

    data = response.json().get("data", [])

    for resp in data:
        full_name = (
            f"{resp.get('name', '')} "
            f"{resp.get('surname', '')} "
            f"{resp.get('middle_name', '')}"
        ).strip()
        username = resp.get("login")
        shaffof_id = resp.get("id")

        phone_number = (resp.get("phone") or "")[:14]
        pinfl = (resp.get("pinfl") or "")[:14]
        organization_name = resp.get("organization_name") or ""

        region = None
        region_data = resp.get("region")
        if region_data:
            region = Region.objects.filter(
                shaffof_region_id=region_data.get("id")
            ).first()

        user_additional = UserAdditionalInformation.objects.filter(pinfl=pinfl).first()

        if user_additional:
            user = user_additional.user
            user.full_name = full_name
            user.phone_number = phone_number
            user.region = region
            user.role = "inspector"
            user.save()

            user_additional.shaffof_id = shaffof_id
            user_additional.organization_name = organization_name
            user_additional.save()
        else:
            user = User(
                username=username,
                full_name=full_name,
                role="inspector",
                phone_number=phone_number,
                region=region,
            )
            user.password = "1234"
            user.save()

            UserAdditionalInformation.objects.create(
                user=user,
                shaffof_id=shaffof_id,
                organization_name=organization_name,
                pinfl=pinfl,
            )

    return "Done"
