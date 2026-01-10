import logging
from celery import shared_task
from apps.device.api.v1.business_logic.camera_service import CameraService
from apps.device.api.v1.business_logic.device import DeviceBusinessLogic
from apps.device.models import BodyCamera


logger = logging.getLogger(__name__)


@shared_task(name="create_daily_camera_snapshots")
def create_daily_camera_snapshots():
    logger.info("Kunlik kamera snapshot task boshlandi")

    service = CameraService()
    result = service.create_snapshots_for_all_cameras()

    logger.info(
        f"Snapshot task yakunlandi. "
        f"Jami: {result['total']}, "
        f"Muvaffaqiyatli: {result['success']}, "
        f"Xato: {result['failed']}"
    )

    return result


@shared_task(name="fetch_body_cameras")
def fetch_body_cameras():
    logger.info("Started fetching body cameras")
    jsession = DeviceBusinessLogic.login_service()
    devices = DeviceBusinessLogic.get_all_devices_service(jsession=jsession)

    logger.info(f"Fetched {len(devices)} body cameras from external service")

    incoming_device_nos = {
        int(device.get("did")) for device in devices if device.get("did")
    }

    existing_device_nos = set(
        BodyCamera.objects.filter(device_no__in=incoming_device_nos).values_list(
            "device_no", flat=True
        )
    )

    new_device_nos = incoming_device_nos - existing_device_nos

    body_cameras = [BodyCamera(device_no=device_no) for device_no in new_device_nos]

    BodyCamera.objects.bulk_create(body_cameras)

    logger.info(
        f"Incoming: {len(incoming_device_nos)}, "
        f"Existing: {len(existing_device_nos)}, "
        f"Added: {len(new_device_nos)}"
    )
