import logging
from celery import shared_task
from apps.device.api.v1.business_logic.camera_service import CameraService

logger = logging.getLogger(__name__)


@shared_task(name="create_daily_camera_snapshots")
def create_daily_camera_snapshots():
    logger.info("Kunlik kamera snapshot task boshlandi !!!")

    service = CameraService()
    result = service.create_snapshots_for_all_cameras()

    logger.info(
        f"Snapshot task yakunlandi. "
        f"Jami: {result['total']}, "
        f"Muvaffaqiyatli: {result['success']}, "
        f"Xato: {result['failed']}"
    )

    return result
