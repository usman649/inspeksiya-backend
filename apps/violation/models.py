from django.db import models
from apps.abstraction import CreatedUpdatedAbstractModel
from django.utils.translation import gettext_lazy as _


class Violation(CreatedUpdatedAbstractModel):
    class ViolationType(models.TextChoices):
        NEW = "new", _("New")
        VIOLATION = "violation", _("Violation")
        CANCELED = "canceled", _("Canceled")
        TECH_PROBLEM = "tech_problem", _("Tech_problem")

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
    description = models.TextField(blank=True, null=True)
    violation_type = models.CharField(
        choices=ViolationType.choices, default=ViolationType.NEW
    )

    def __str__(self):
        return str(self.id)

    class Meta:
        ordering = ("-created_at",)
