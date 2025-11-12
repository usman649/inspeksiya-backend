from django.db import models
from apps.abstraction.base_model import CreatedUpdatedAbstractModel
from django.utils.translation import gettext_lazy as _


class BodyCamera(CreatedUpdatedAbstractModel):
    class BodyCameraType(models.TextChoices):
        BC = "bc", _("Bc")

    inspector = models.OneToOneField(
        "authentication.User",
        on_delete=models.SET_NULL,
        null=True,
        related_name="inspector_body_cam",
    )
    device_no = models.PositiveIntegerField()
    given_at = models.DateField(blank=True, null=True)
    body_camera_type = models.CharField(
        choices=BodyCameraType.choices, default=BodyCameraType.BC
    )

    def __str__(self):
        return str(self.device_no)

    class Meta:
        ordering = ("-created_at",)


class Camera(CreatedUpdatedAbstractModel):
    name = models.CharField(max_length=255)
    facility = models.ForeignKey(
        "object.Facility", on_delete=models.CASCADE, related_name="cameras"
    )
    device_no = models.CharField(max_length=100)
    verification_code = models.CharField(max_length=255, null=True, blank=True)
    devic_token = models.CharField(max_length=255, null=True, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.device_no} - {self.name} - {self.facility}"


class Tablet(CreatedUpdatedAbstractModel):
    class TabletType(models.TextChoices):
        BC = "bc", _("Bc")

    name = models.CharField(max_length=255)
    inspector = models.OneToOneField(
        "authentication.User",
        on_delete=models.SET_NULL,
        null=True,
        related_name="inspector_tablet",
    )
    device_no = models.PositiveIntegerField()
    given_at = models.DateField(blank=True, null=True)
    tablet_type = models.CharField(choices=TabletType.choices, default=TabletType.BC)
