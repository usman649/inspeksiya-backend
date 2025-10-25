from django.db import models
from apps.abstraction.base_model import CreatedUpdatedAbstractModel


class BodyCamera(CreatedUpdatedAbstractModel):
    inspector = models.OneToOneField("authentication.User", on_delete=models.SET_NULL, null=True, related_name="inspector_body_cam")
    device_no = models.PositiveIntegerField()

    def __str__(self):
        return str(self.device_no)
    
    class Meta:
        ordering = ("-created_at",)