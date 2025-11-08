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
    shaffof_facility_id = models.IntegerField(blank=True, null=True)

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


class Application(CreatedUpdatedAbstractModel):
    class ApplicationType(models.TextChoices):
        REGISTRATION = "registration", _("Registration")
        RE_REGISTRATION = "re_registration", _("Re_registration")
        COMMISSIONING = "commissioning", _("COMMISSIONING")

    class ApplicationStatus(models.TextChoices):
        NEW = "new", _("Yangi")
        ACCEPTED = "accepted", _("Qabul qilingan")
        REJECTED = "rejected", _("Rad etilgan")

    application_type = models.CharField(
        choices=ApplicationType.choices, default=ApplicationType.REGISTRATION
    )
    user_type = models.CharField(max_length=255)
    task_id = models.IntegerField()
    district = models.ForeignKey(
        "object.City",
        on_delete=models.SET_NULL,
        null=True,
        related_name="application_city",
    )
    status = models.CharField(
        choices=ApplicationStatus.choices, default=ApplicationStatus.NEW
    )
    deadline = models.DateTimeField()
    end_term_work = models.DateField()
    organization_name = models.CharField(max_length=255)
    stir = models.IntegerField()
    pinfl = models.CharField(max_length=255)
    lat = models.FloatField()
    long = models.FloatField()
    full_name = models.CharField(max_length=255)
    legal_opf = models.CharField(max_length=255)
    linear_type = models.CharField(max_length=255)
    address = models.CharField(max_length=255)
    administrative_status = models.CharField(max_length=255)
    passport = models.CharField(max_length=255)
    phone = models.CharField(max_length=255)
    email = models.EmailField()
    object_name = models.CharField(max_length=255)
    cadastral_number = models.CharField(max_length=255)
    reestr_number = models.CharField(max_length=255)
    tip_object = models.CharField(max_length=255)
    vid_object = models.CharField(max_length=255)
    is_accepted = models.BooleanField(default=False)
    location_building = models.CharField(max_length=255)
    inspector_sent_at = models.DateTimeField()
    inspector_answered_at = models.DateTimeField()
    category_object_dictionary = models.CharField(max_length=255)
    construction_works = models.CharField(max_length=255)
    number_protocol = models.CharField(max_length=255)
    date_protocol = models.DateField()
    rejected_before = models.BooleanField(default=False)
    cost = models.CharField(max_length=255)
    object_parallel_design_number = models.CharField(max_length=255)
    object_parallel_design_date = models.DateTimeField()
    object_state_program_number = models.CharField(max_length=255)
    object_state_program_date = models.DateTimeField()
    confirming_laboratory = models.CharField(max_length=255)
    specialists_certificates = models.CharField(max_length=255)
    rejection_comment = models.CharField(max_length=255)
    contract_file = models.CharField(max_length=255)
    organization_projects = models.CharField(max_length=255)
    file_energy_efficiency = models.FileField(upload_to="application_files/", null=True)
    inspection_comment = models.CharField(max_length=255)
    agree_ofert = models.IntegerField()
    inspector = models.ForeignKey(
        "authentication.User",
        on_delete=models.SET_NULL,
        related_name="applications",
        null=True,
    )
    inspector_comment = models.CharField(max_length=255)
    rejected_at = models.DateTimeField()
    confirmed_at = models.DateTimeField()
    shaffof_id = models.IntegerField()
    shaffof_created_at = models.DateTimeField()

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
