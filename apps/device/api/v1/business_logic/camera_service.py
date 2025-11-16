import logging
import requests
from typing import Optional
from django.conf import settings
from django.core.files.base import ContentFile
from apps.device.models import Camera, Image

logger = logging.getLogger(__name__)


class CameraServiceException(Exception):
    pass


class CameraService:
    def __init__(self):
        self.base_url = settings.CAMERA_BASE_URL
        self.api_key = settings.CAMERA_APP_KEY
        self.api_secret = settings.CAMERA_SECRET_KEY
        self._token = None

    def get_token(self) -> str:

        url = f"{self.base_url}/api/hccgw/platform/v1/token/get"
        body = {
            "appKey": self.api_key,
            "secretKey": self.api_secret,
        }

        try:
            response = requests.post(url, json=body, timeout=10)
            response.raise_for_status()

            data = response.json()
            token = data.get("data", {}).get("accessToken")

            if not token:
                raise CameraServiceException("Token not found in response")

            self._token = token
            return token

        except requests.RequestException as e:
            logger.error(f"Failed to get token: {str(e)}")
            raise CameraServiceException(f"Token retrieval failed: {str(e)}")

    def get_snapshot_url(self, device_no: str) -> Optional[str]:

        url = f"{self.base_url}/api/hccgw/resource/v1/device/capturePic"
        body = {"deviceSerial": device_no, "channelNo": "1"}

        try:
            if not self._token:
                self.get_token()

            response = requests.post(
                url, json=body, headers={"Token": self._token}, timeout=15
            )
            response.raise_for_status()

            data = response.json()

            if data.get("errorCode") == "0":
                snapshot_data = data.get("data", {})
                if snapshot_data.get("isEncrypted") != 1:
                    return snapshot_data.get("captureUrl")

            logger.warning(
                f"Snapshot not available for device {device_no}: "
                f"errorCode={data.get('errorCode')}"
            )
            return None

        except requests.RequestException as e:
            logger.error(f"Failed to get snapshot URL for {device_no}: {str(e)}")
            return None

    def download_snapshot(self, snapshot_url: str) -> Optional[bytes]:
        try:
            response = requests.get(snapshot_url, timeout=30)
            response.raise_for_status()

            content = response.content

            if len(content) == 0:
                logger.warning(f"Empty image content from {snapshot_url}")
                return None

            logger.info(f"Downloaded snapshot, size: {len(content)} bytes")
            return content

        except requests.RequestException as e:
            logger.error(f"Failed to download snapshot from {snapshot_url}: {str(e)}")
            return None

    def create_snapshot_for_camera(self, camera: Camera) -> Optional[Image]:

        try:
            snapshot_url = self.get_snapshot_url(camera.device_no)
            if not snapshot_url:
                logger.warning(f"No snapshot URL for camera {camera.device_no}")
                return None

            image_content = self.download_snapshot(snapshot_url)
            if not image_content:
                logger.warning(
                    f"Failed to download image for camera {camera.device_no}"
                )
                return None

            filename = f"camera_{camera.device_no}_{camera.id}.jpg"
            image_file = ContentFile(image_content, name=filename)

            image_instance = Image.objects.create(camera=camera, image=image_file)

            logger.info(
                f"Successfully created snapshot for camera {camera.device_no}, "
                f"image ID: {image_instance.id}"
            )
            return image_instance

        except Exception as e:
            logger.error(
                f"Failed to create snapshot for camera {camera.device_no}: {str(e)}",
                exc_info=True,
            )
            return None

    def create_snapshots_for_all_cameras(self) -> dict:

        cameras = Camera.objects.filter(is_active=True).select_related("facility")
        total = cameras.count()

        if total == 0:
            logger.info("No active cameras found")
            return {"total": 0, "success": 0, "failed": 0}

        success_count = 0
        failed_count = 0
        failed_cameras = []

        logger.info(f"Starting snapshot creation for {total} cameras")

        for camera in cameras:
            image = self.create_snapshot_for_camera(camera)
            if image:
                success_count += 1
            else:
                failed_count += 1
                failed_cameras.append(camera.device_no)

        result = {
            "total": total,
            "success": success_count,
            "failed": failed_count,
            "failed_cameras": failed_cameras,
        }

        logger.info(
            f"Snapshot creation completed: {success_count} succeeded, "
            f"{failed_count} failed out of {total} cameras"
        )

        return result
