from django.contrib import admin
from apps.authentication.models import User
from apps.object.models import (
    City,
    Region,
    Organization,
    BuildingObject,
    BuildingObjectFile,
    BuildingObjectStatus,
)


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ["id", "username", "phone_number", "is_active"]
    list_filter = ["is_active", "created_at"]
    search_fields = ["username", "phone_number"]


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
    search_fields = ["name", "building_object__name", "director_full_name"]
    raw_id_fields = ["building_object"]


@admin.register(BuildingObjectFile)
class BuildingObjectFileAdmin(admin.ModelAdmin):
    list_display = ["id", "doc_type"]
    search_fields = ["doc_type", "building_object__name"]
    raw_id_fields = ["building_object"]


@admin.register(BuildingObjectStatus)
class BuildingObjectStatusAdmin(admin.ModelAdmin):
    list_display = ["id", "status", "name"]
    search_fields = ["name", "building_object__name"]
    list_filter = ["status"]
    raw_id_fields = ["building_object"]


class BuildingObjectStatusTabularInline(admin.TabularInline):
    model = BuildingObjectStatus
    extra = 0


class BuildingObjectFileTabularInline(admin.TabularInline):
    model = BuildingObjectFile
    extra = 0


class OrganizationTabularInline(admin.TabularInline):
    model = Organization
    extra = 0


@admin.register(BuildingObject)
class BuildingObjectAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "name",
        "square",
        "storeys_number",
        "building_object_type",
        "building_type",
        "address",
        "status",
    ]
    search_fields = ["name", "address"]
    list_filter = ["status", "building_object_type", "building_type"]
    raw_id_fields = ["city", "inspector"]
    inlines = [
        BuildingObjectStatusTabularInline,
        BuildingObjectFileTabularInline,
        OrganizationTabularInline,
    ]
