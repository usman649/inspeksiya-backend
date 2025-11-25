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

    create_inspectors = []
    update_inspectors = []
    create_additionals = []
    update_additionals = []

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
            update_inspectors.append(user)

            user_additional.shaffof_id = shaffof_id
            user_additional.organization_name = organization_name
            update_additionals.append(user_additional)
        else:
            user = User(
                username=username,
                full_name=full_name,
                role="inspector",
                phone_number=phone_number,
                region=region,
            )
            user.password = "1234"
            create_inspectors.append(user)

            user_additional = UserAdditionalInformation(
                user=user,
                shaffof_id=shaffof_id,
                organization_name=organization_name,
                pinfl=pinfl,
            )
            create_additionals.append(user_additional)

    if create_inspectors:
        User.objects.bulk_create(create_inspectors)

    if create_additionals:
        UserAdditionalInformation.objects.bulk_create(create_additionals)

    if update_inspectors:
        User.objects.bulk_update(
            update_inspectors, ["full_name", "phone_number", "region", "role"]
        )

    if update_additionals:
        UserAdditionalInformation.objects.bulk_update(
            update_additionals, ["shaffof_id", "organization_name"]
        )

    return "Done"
