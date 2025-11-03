from django.contrib import admin
from django import forms
from django.utils import timezone
from apps.authentication.models import User, UserAdditionalInformation, Attendance
from django.core.exceptions import ValidationError
from apps.object.models import (
    City,
    Region,
    Organization,
    Facility,
    FacilityFile,
    FacilityStatus,
    Application,
    Conclution,
)
from apps.core.models import Event
from apps.device.models import BodyCamera, Camera
from apps.violation.models import Violation


@admin.register(Conclution)
class ConclutionsAdmin(admin.ModelAdmin):
    list_display = ["id", "inspector", "facility", "created_at", "ended_at"]
    search_fields = ["inspector__name", "facility__name"]


@admin.register(Violation)
class ViolationAdmin(admin.ModelAdmin):
    list_display = ["id", "facility", "created_at"]
    search_fields = ["facility__name", "id"]


@admin.register(BodyCamera)
class BodyCameraAdmin(admin.ModelAdmin):
    list_display = ["id", "inspector", "device_no"]
    search_fields = ["device_no"]


@admin.register(Camera)
class CameraAdmin(admin.ModelAdmin):
    list_display = ["id", "facility", "device_no"]


class UserAdditionalInformationInline(admin.TabularInline):
    model = UserAdditionalInformation
    extra = 0


class AttendanceAdminForm(forms.ModelForm):
    class Meta:
        model = Attendance
        fields = "__all__"

    def clean(self):
        cleaned_data = super().clean()
        user = cleaned_data.get("user")
        attendance_date = cleaned_data.get("date") or timezone.now()

        if (
            Attendance.objects.filter(user=user, date=attendance_date)
            .exclude(pk=self.instance.pk)
            .exists()
        ):
            raise ValidationError(
                message="{} sanasida bu foydalanuvchi "
                "uchun attendance allaqachon yaratilgan.".format(attendance_date.date())
            )

        return cleaned_data


class UserAttendanceInline(admin.TabularInline):
    model = Attendance
    form = AttendanceAdminForm
    extra = 0


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ["id", "username", "phone_number", "role", "is_active"]
    list_filter = ["is_active", "created_at"]
    search_fields = ["username", "phone_number"]
    inlines = [UserAdditionalInformationInline, UserAttendanceInline]


@admin.register(Region)
class RegionAdmin(admin.ModelAdmin):
    list_display = ["id", "name"]
    search_fields = ["name"]


@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ["id", "name"]
    search_fields = ["name"]
    raw_id_fields = ["region"]


@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ["id", "name", "type", "address", "director_full_name"]
    search_fields = ["name", "facility__name", "director_full_name"]
    raw_id_fields = ["facility"]


@admin.register(FacilityFile)
class FacilityFileAdmin(admin.ModelAdmin):
    list_display = ["id", "doc_type"]
    search_fields = ["doc_type", "facility__name"]
    raw_id_fields = ["facility"]


@admin.register(FacilityStatus)
class FacilityStatusAdmin(admin.ModelAdmin):
    list_display = ["id", "status", "name"]
    search_fields = ["name", "facility__name"]
    list_filter = ["status"]
    raw_id_fields = ["facility"]


class FacilityStatusTabularInline(admin.TabularInline):
    model = FacilityStatus
    extra = 0


class FacilityFileTabularInline(admin.TabularInline):
    model = FacilityFile
    extra = 0


class OrganizationTabularInline(admin.TabularInline):
    model = Organization
    extra = 0


@admin.register(Facility)
class FacilityAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "name",
        "square",
        "storeys_number",
        "facility_ownership",
        "facility_type",
        "address",
        "status",
    ]
    search_fields = ["name", "address"]
    list_filter = ["status", "facility_ownership", "facility_type"]
    raw_id_fields = ["city", "inspector"]
    inlines = [
        FacilityStatusTabularInline,
        FacilityFileTabularInline,
        OrganizationTabularInline,
    ]


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "title",
        "date",
    ]
    search_fields = ["title", "date"]
    list_filter = ["date", "created_at"]
    raw_id_fields = ["owner", "participants"]


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "application_type",
        "inspector",
        "task_id",
        "district",
        "status",
        "deadline",
    ]
    list_filter = ["application_type", "status"]
