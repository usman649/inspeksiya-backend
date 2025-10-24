from django.db import models
from apps.abstraction.base_model import CreatedUpdatedAbstractModel
from django.core.validators import RegexValidator
from django.utils.translation import gettext_lazy as _


class Region(CreatedUpdatedAbstractModel):
    name = models.CharField(max_length=255)
    shaffof_region_id = models.IntegerField(blank=True, null=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ("-created_at",)


class City(CreatedUpdatedAbstractModel):
    region = models.ForeignKey(
        "object.Region", related_name="cities", on_delete=models.CASCADE
    )
    name = models.CharField(max_length=255)
    shaffof_city_id = models.IntegerField(blank=True, null=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ("-created_at",)


class Facility(CreatedUpdatedAbstractModel):
    class FacilityOwnership(models.TextChoices):
        GOVERNMENT = "government", _("Government")
        PRIVATE = "private", _("Private")

    class FacilityType(models.TextChoices):
        SCHOOL = "school", _("School")
        HOUSE = "house", _("House")
        RESIDENTAL_COMPLEX = "residental_complex", _("Residential_complex")
        HIGH_RISE = "high_rise", _("High_rise")
        OTHER = "other", _("Other")

    class FacilityStage(models.TextChoices):
        PENDING = "pending", _("Pending")
        IN_PROCESS = "in_process", _("In_process")
        FINISHED = "finished", _("Finished")

    inspector = models.ForeignKey("authentication.User", on_delete=models.PROTECT)
    city = models.ForeignKey(
        "object.City", related_name="facilities", on_delete=models.CASCADE
    )
    name = models.CharField(max_length=255)
    square = models.FloatField()
    storeys_number = models.PositiveIntegerField(default=0)
    facility_ownership = models.CharField(
        choices=FacilityOwnership.choices, default=FacilityOwnership.GOVERNMENT
    )
    facility_type = models.CharField(
        choices=FacilityType.choices, default=FacilityType.HOUSE
    )
    latitude = models.FloatField(default=0.0)
    longitude = models.FloatField(default=0.0)
    address = models.CharField(max_length=255)
    status = models.CharField(
        choices=FacilityStage.choices, default=FacilityStage.PENDING
    )

    def __str__(self):
        return self.name

    class Meta:
        ordering = ("-created_at",)


class FacilityFile(CreatedUpdatedAbstractModel):
    class DocType(models.TextChoices):
        VERDICT = "verdict", _("Verdict")
        APZ = "apz", _("Apz")
        PROJECT = "project", _("Project")
        PLAN = "plan", _("Plan")

    facility = models.ForeignKey(
        "object.Facility", on_delete=models.CASCADE, related_name="files"
    )
    doc_type = models.CharField(choices=DocType.choices, default=DocType.VERDICT)
    file = models.FileField(upload_to="facility/")

    def __str__(self):
        return self.doc_type

    class Meta:
        ordering = ("-created_at",)


class FacilityStatus(CreatedUpdatedAbstractModel):
    class FacilityStatusType(models.TextChoices):
        PENDING = "pending", _("Pending")
        IN_PROCESS = "in_process", _("In_process")
        DELAY = "delay", _("Delay")
        FINISHED = "finished", _("Finished")

    facility = models.ForeignKey(
        "object.Facility",
        on_delete=models.CASCADE,
        related_name="facility_status",
    )
    name = models.CharField(max_length=255)
    status = models.CharField(
        choices=FacilityStatusType.choices,
        default=FacilityStatusType.PENDING,
    )
    start_date = models.DateField()
    end_date = models.DateField()

    def __str__(self):
        return self.name

    class Meta:
        ordering = ("-created_at",)


class Organization(CreatedUpdatedAbstractModel):
    class OrganizationType(models.TextChoices):
        BUILDING = "building", _("Building")
        PLANNER = "planner", _("Planner")

    facility = models.ForeignKey(
        "object.Facility",
        on_delete=models.CASCADE,
        related_name="responsible_organizations",
        blank=True,
        null=True,
    )
    type = models.CharField(
        choices=OrganizationType.choices, default=OrganizationType.PLANNER
    )
    name = models.CharField(max_length=255)
    inn = models.CharField(
        max_length=9,
        validators=[RegexValidator(r"^\d{9}$", message="INN must be 9 digets")],
    )
    address = models.CharField(max_length=255)
    director_full_name = models.CharField(max_length=255)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ("-created_at",)


class Conclution(CreatedUpdatedAbstractModel):
    inspector = models.ForeignKey(
        "authentication.User",
        on_delete=models.SET_NULL,
        null=True,
        related_name="conclution_inspector",
    )
    compliance = models.ForeignKey(
        "authentication.User",
        on_delete=models.SET_NULL,
        related_name="conclution_compliance",
        blank=True,
        null=True,
    )
    facility = models.ForeignKey(
        "object.Facility",
        on_delete=models.SET_NULL,
        null=True,
        related_name="conclution_facility",
    )
    comment = models.TextField(blank=True, null=True)
    ended_at = models.DateTimeField(blank=True, null=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return str(self.id)

    class Meta:
        ordering = ("-created_at",)
