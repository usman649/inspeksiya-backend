from django.db import models
from apps.abstraction.base_model import CreatedUpdatedAbstractModel
from django.core.validators import RegexValidator
from django.utils.translation import gettext_lazy as _


class RegionChoices(models.TextChoices):
    TASHKENT_CITY = "tashkent_city", "Toshkent shahri"
    TASHKENT = "tashkent", "Toshkent viloyati"
    SAMARKAND = "samarkand", "Samarqand viloyati"
    FERGANA = "fergana", "Farg‘ona viloyati"
    ANDIJAN = "andijan", "Andijon viloyati"
    NAMANGAN = "namangan", "Namangan viloyati"
    BUKHARA = "bukhara", "Buxoro viloyati"
    NAVOI = "navoi", "Navoiy viloyati"
    KASHKADARYA = "kashkadarya", "Qashqadaryo viloyati"
    SURKHANDARYA = "surkhandarya", "Surxondaryo viloyati"
    JIZZAKH = "jizzakh", "Jizzax viloyati"
    SIRDARYA = "sirdarya", "Sirdaryo viloyati"
    KHOREZM = "khorezm", "Xorazm viloyati"
    QORAQALPOGISTON = "karakalpakstan", "Qoraqalpog‘iston Respublikasi"


class Region(CreatedUpdatedAbstractModel):
    name = models.CharField(max_length=255)
    shaffof_region_id = models.IntegerField(blank=True, null=True)
    region_choices = models.CharField(
        max_length=50, choices=RegionChoices.choices, null=True, blank=True
    )

    def __str__(self):
        return self.name

    class Meta:
        unique_together = ("region_choices",)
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
    class FacilityApplicationType(models.TextChoices):
        REGISTRATION = "registration", _("Registration")
        RE_REGISTRATION = "re_registration", _("Re_registration")
        COMMISSIONING = "commissioning", _("Commissioning")
        FACILITY = "facility", _("Facility")

    facility_application_type = models.CharField(
        choices=FacilityApplicationType.choices,
        default=FacilityApplicationType.FACILITY,
    )
    inspector = models.ForeignKey(
        "authentication.User", on_delete=models.SET_NULL, blank=True, null=True
    )
    region = models.ForeignKey(
        "object.Region",
        related_name="facilities",
        on_delete=models.CASCADE,
        blank=True,
        null=True,
    )
    city = models.ForeignKey(
        "object.City",
        related_name="facilities",
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
    )
    shaffof_id = models.IntegerField(blank=True, null=True)
    task_id = models.IntegerField(blank=True, null=True)
    name = models.CharField(max_length=255, blank=True, null=True)
    start_time = models.TimeField(null=True, blank=True)
    object_name = models.CharField(blank=True, null=True)
    payment_deadline = models.DateTimeField(blank=True, null=True)
    deadline = models.DateTimeField(blank=True, null=True)
    cadastral_number = models.CharField(max_length=255, blank=True, null=True)
    construction_works = models.CharField(max_length=255, blank=True, null=True)
    location_building = models.CharField(max_length=255, blank=True, null=True)
    number_protocol = models.CharField(max_length=255, blank=True, null=True)
    reestr_number = models.CharField(max_length=255, blank=True, null=True)
    total_price = models.CharField(max_length=255, blank=True, null=True)
    price_supervision_service = models.CharField(max_length=255, blank=True, null=True)
    lat = models.CharField(blank=True, null=True)
    long = models.CharField(blank=True, null=True)
    stir = models.CharField(max_length=255, blank=True, null=True)
    phone = models.CharField(max_length=255, blank=True, null=True)
    cost = models.CharField(max_length=255, blank=True, null=True)
    rekvizit = models.JSONField(blank=True, null=True)
    inspector_comment = models.TextField(blank=True, null=True)
    object_type = models.JSONField(blank=True, null=True)
    difficulty_category = models.JSONField(blank=True, null=True)
    funding_source = models.JSONField(blank=True, null=True)
    sphere = models.JSONField(blank=True, null=True)
    statistics = models.JSONField(blank=True, null=True)

    def __str__(self):
        return self.name or ""

    class Meta:
        ordering = ("-created_at",)


class FacilitySupervisors(CreatedUpdatedAbstractModel):
    facility = models.ForeignKey(
        "object.Facility", on_delete=models.CASCADE, related_name="supervisors"
    )
    fish = models.CharField(max_length=255, blank=True, null=True)
    phone_number = models.CharField(max_length=255, blank=True, null=True)
    organization_name = models.CharField(max_length=255, blank=True, null=True)
    identification_number = models.CharField(max_length=255, blank=True, null=True)
    role = models.JSONField(blank=True, null=True)


class FacilityApplicationStatus(CreatedUpdatedAbstractModel):
    class FacilityApplicationStatusType(models.TextChoices):
        NEW = "new", _("New")
        INSPECTOR = "inspector", _("Inspector")
        REGISTER = "register", _("Register")
        ACCEPTED = "accepted", _("Accepted")
        REJECTED = "rejected", _("Rejected")
        CANCELLED = "cancelled", _("Cancelled")
        INSPECTOR_DIRECTOR = "inspector_director", _("Inspector_director")

    facility = models.ForeignKey(
        "object.Facility",
        on_delete=models.CASCADE,
        related_name="facility_application_status",
    )
    status = models.CharField(
        choices=FacilityApplicationStatusType.choices,
        default=FacilityApplicationStatusType.NEW,
    )


class FacilityBlocks(CreatedUpdatedAbstractModel):
    facility = models.ForeignKey(
        "object.Facility", on_delete=models.CASCADE, related_name="blocks"
    )
    shaffof_block_id = models.IntegerField(blank=True, null=True)
    name = models.CharField(max_length=255, blank=True, null=True)
    type = models.JSONField(blank=True, null=True)
    floor = models.CharField(max_length=255, blank=True, null=True)
    construction_area = models.CharField(max_length=255, blank=True, null=True)
    height = models.CharField(max_length=255, blank=True, null=True)
    length = models.CharField(max_length=255, blank=True, null=True)
    end_date = models.DateField(blank=True, null=True)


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
        IN_PROCESS = "in_process", _("In_process")
        FREEZED = "freezed", _("Freezed")
        STOPPED = "stopped", _("Stopped")
        FINISHED = "finished", _("Finished")
        CANCELLED = "cancelled", _("Cancelled")

    facility = models.ForeignKey(
        "object.Facility",
        on_delete=models.CASCADE,
        related_name="facility_status",
    )
    status = models.CharField(
        choices=FacilityStatusType.choices,
        default=FacilityStatusType.IN_PROCESS,
    )

    def __str__(self):
        return str(self.id)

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
    is_viewed = models.BooleanField(default=False)

    def __str__(self):
        return str(self.id)
