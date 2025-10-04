from django.db import models
from apps.abstraction import CreatedUpdatedAbstractModel
from apps.object.models import Facility


class Violation(CreatedUpdatedAbstractModel):
    facility = models.ForeignKey(
        Facility, on_delete=models.CASCADE, related_name="facility_violation"
    )
    video = models.FileField(upload_to="violations/videos/")

    def __str__(self):
        return str(self.id)

    class Meta:
        ordering = ("-created_at",)
