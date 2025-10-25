from django.db import models
from apps.abstraction import CreatedUpdatedAbstractModel


class Violation(CreatedUpdatedAbstractModel):
    facility = models.ForeignKey(
        "object.Facility", on_delete=models.CASCADE, related_name="facility_violation"
    )
    inspector = models.ForeignKey(
        "authentication.User",
        on_delete=models.SET_NULL,
        null=True,
        related_name="inspector_violation",
    )
    video = models.FileField(upload_to="violations/videos/")
    image = models.FileField(upload_to="violations/images/")
    is_resolved = models.BooleanField(default=False)

    def __str__(self):
        return str(self.id)

    class Meta:
        ordering = ("-created_at",)
