from django.db import models
from apps.abstraction.base_model import CreatedUpdatedAbstractModel
from django.utils.translation import gettext_lazy as _


class BodyCamera(CreatedUpdatedAbstractModel):
    class BodyCameraType(models.TextChoices):
        BC01 = "bc01", _("BC01")
        BC02 = "bc02", _("BC02")
        BC03 = "bc03", _("BC03")

    inspector = models.OneToOneField(
        "authentication.User",
        on_delete=models.SET_NULL,
        null=True,
        related_name="inspector_body_cam",
    )
    device_no = models.PositiveIntegerField()
    given_at = models.DateField(blank=True, null=True)
    body_camera_type = models.CharField(
        choices=BodyCameraType.choices, default=BodyCameraType.BC01
    )

    def __str__(self):
        return str(self.device_no)

    class Meta:
        ordering = ("-created_at",)


class Camera(CreatedUpdatedAbstractModel):

    class CameraType(models.TextChoices):
        PTZ = "ptz", _("Ptz")
        IP = "ip", _("Ip")

    name = models.CharField(max_length=255)
    facility = models.ForeignKey(
        "object.Facility", on_delete=models.CASCADE, related_name="cameras"
    )
    device_no = models.CharField(max_length=100)
    verification_code = models.CharField(max_length=255, null=True, blank=True)
    devic_token = models.CharField(max_length=255, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    camera_type = models.CharField(choices=CameraType.choices, default=CameraType.IP)
    channel = models.PositiveIntegerField(null=True)

    def __str__(self):
        return f"{self.device_no} - {self.name} - {self.facility}"


class Tablet(CreatedUpdatedAbstractModel):
    class TabletType(models.TextChoices):
        IPAD = "ipad", _("iPad")
        SAMSUNG = "samsung", _("Samsung")
        HUAWEI = "huawei", _("Huawei")
        LENOVO = "lenovo", _("Lenovo")
        XIAOMI = "xiaomi", _("Xiaomi")
        MICROSOFT_SURFACE = "microsoft_surface", _("Microsoft Surface")
        AMAZON_FIRE = "amazon_fire", _("Amazon Fire")
        HONOR = "honor", _("Honor")
        REALME = "realme", _("Realme")
        TECNO = "tecno", _("Tecno")

    name = models.CharField(max_length=255)
    inspector = models.OneToOneField(
        "authentication.User",
        on_delete=models.SET_NULL,
        null=True,
        related_name="inspector_tablet",
    )
    device_no = models.CharField()
    given_at = models.DateField(blank=True, null=True)
    tablet_type = models.CharField(
        choices=TabletType.choices, default=TabletType.SAMSUNG
    )


class Image(CreatedUpdatedAbstractModel):
    camera = models.ForeignKey(
        "Camera",
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="camera_images",
    )
    image = models.FileField(upload_to="camera_images/")

    def __str__(self):
        return f"Image {self.id}"


class TabletData(CreatedUpdatedAbstractModel):
    class ConnectionStatus(models.TextChoices):
        HAS_INTERNET = "has_internet", _("Has internet")
        NO_INTERNET = "no_internet", _("No internet")

    device_id = models.CharField(max_length=255)
    lat = models.CharField()
    long = models.CharField()
    battery_percentage = models.PositiveSmallIntegerField()
    connection_status = models.CharField(
        choices=ConnectionStatus.choices, default=ConnectionStatus.HAS_INTERNET
    )

    def __str__(self):
        return str(self.id)


class CameraVPN(CreatedUpdatedAbstractModel):
    name = models.CharField(max_length=255)
    user = models.ForeignKey(
        "authentication.User",
        on_delete=models.SET_NULL,
        null=True,
        related_name="cameras_vpn_user",
    )
    facility = models.ForeignKey(
        "object.Facility", on_delete=models.CASCADE, related_name="cameras_vpn_facility"
    )
    is_active = models.BooleanField(default=True)
    private_key = models.CharField(max_length=255)
    address = models.CharField(max_length=50, unique=True)
    camera_vpn_peer = models.ForeignKey(
        "device.CameraVPNPeer",
        on_delete=models.SET_NULL,
        null=True,
        related_name="cameras_vpn_peer",
    )

    def __str__(self):
        return self.name
    

class CameraVPNUrl(CreatedUpdatedAbstractModel):

    class CameraVPNType(models.TextChoices):
        HIKVISION = "hikvision", _("Hikvision")
        DAHUA = "dahua", _("Dahua")
        EZVIZ = "ezviz", _("Ezviz")
        OTHER = "other", _("Other")

    camera_vpn = models.ForeignKey("device.CameraVPN", on_delete=models.CASCADE, related_name="camera_vpn_urls")
    camera_vpn_type = models.CharField(
        choices=CameraVPNType.choices, default=CameraVPNType.HIKVISION
    )
    url = models.CharField(max_length=255)

    def __str__(self):
        return self.url


class CameraVPNPeer(CreatedUpdatedAbstractModel):
    publik_key = models.CharField(max_length=255)
    allowed_ip = models.CharField(max_length=50)
    endpoint = models.CharField(max_length=50)
    persistent_keep_alive = models.PositiveIntegerField(default=25)

    def __str__(self):
        return str(self.id)


class CameraVPNOperator(CreatedUpdatedAbstractModel):
    user = models.ForeignKey(
        "authentication.User",
        on_delete=models.SET_NULL,
        null=True,
        related_name="cameras_vpn_operator_user",
    )
    address = models.CharField(max_length=50, unique=True)
    private_key = models.CharField(max_length=255)
    camera_vpn_peer = models.ForeignKey(
        "device.CameraVPNPeer",
        on_delete=models.SET_NULL,
        null=True,
        related_name="cameras_vpn_operator_peer",
    )
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return str(self.id)