from django.db import models
from apps.abstraction import CreatedUpdatedAbstractModel
from django.utils.translation import gettext_lazy as _


class Violation(CreatedUpdatedAbstractModel):
    class ViolationStatus(models.TextChoices):
        NEW = "new", _("New")
        VIOLATION = "violation", _("Violation")
        CANCELED = "canceled", _("Canceled")
        TECH_PROBLEM = "tech_problem", _("Tech_problem")

    class ViolationType(models.TextChoices):
        TECHNICAL_SAFETY = "technical_safety", "Texnika Xavfsizligi (kaska + jilet)"
        PROJECT_COMPLIANCE = (
            "project_compliance",
            "Loyiha hujjatlariga moslik (necha qavatligi, balkon)",
        )
        WASTE_PRESENCE = "waste_presence", "Musr bor yo'qligi"
        EQUIPMENT_COUNT = "equipment_count", "Texnikalar sanog'i"
        CAR_WASH = "car_wash", "Avtomoyka tashkil etilganligi"
        ACTION_DETECTED = "action_detected", "Harakat aniqlangan"

    facility = models.ForeignKey(
        "object.Facility", on_delete=models.CASCADE, related_name="facility_violation"
    )
    inspector = models.ForeignKey(
        "authentication.User",
        on_delete=models.SET_NULL,
        null=True,
        related_name="inspector_violation",
    )
    video = models.FileField(upload_to="violations/videos/", blank=True, null=True)
    image = models.FileField(upload_to="violations/images/", blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    violation_status = models.CharField(
        choices=ViolationStatus.choices, default=ViolationStatus.NEW
    )
    violation_type = models.CharField(
        choices=ViolationType.choices,
        default=ViolationType.TECHNICAL_SAFETY,
        max_length=100,
    )

    violation_ai_data = models.JSONField(blank=True, null=True)


    def __str__(self):
        return str(self.id)

    class Meta:
        ordering = ("-created_at",)


class OperatorViolation(CreatedUpdatedAbstractModel):
    class OperatorViolationStatus(models.TextChoices):
        NEW = "new", _("New")
        IN_PROCESS = "in_process", _("In process")
        CANCELED = "canceled", _("Canceled")
        RESOLVED = "resolved", _("Resolved")
        TECH_PROBLEM = "tech_problem", _("Tech problem")

    class OperatorViolationType(models.TextChoices):
        TECHNICAL_SAFETY = "technical_safety", "Texnika Xavfsizligi (kaska + jilet)"
        PROJECT_COMPLIANCE = (
            "project_compliance",
            "Loyiha hujjatlariga moslik (necha qavatligi, balkon)",
        )
        WASTE_PRESENCE = "waste_presence", "Musr bor yo'qligi"
        EQUIPMENT_COUNT = "equipment_count", "Texnikalar sanog'i"
        CAR_WASH = "car_wash", "Avtomoyka tashkil etilganligi"
        ACTION_DETECTED = "action_detected", "Harakat aniqlangan"

    facility = models.ForeignKey(
        "object.Facility",
        on_delete=models.CASCADE,
        related_name="facility_operator_violation",
    )
    inspector = models.ForeignKey(
        "authentication.User",
        on_delete=models.SET_NULL,
        null=True,
        related_name="inspector_operator_violation",
    )
    operator_violation_type = models.CharField(
        choices=OperatorViolationType.choices,
        default=OperatorViolationType.TECHNICAL_SAFETY,
        max_length=100,
    )
    operator_violation_status = models.CharField(
        choices=OperatorViolationStatus.choices,
        default=OperatorViolationStatus.NEW,
        max_length=100,
    )
    description = models.TextField(null=True, blank=True)
    files = models.FileField(upload_to="operator_violation/video/")

    def __str__(self):
        return str(self.id)

    class Meta:
        ordering = ("-created_at",)
