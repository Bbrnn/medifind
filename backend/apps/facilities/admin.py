from django.contrib import admin
from .models import (
    HealthcareFacility,
    FacilityRepresentativeAssignment,
)


@admin.register(HealthcareFacility)
class HealthcareFacilityAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "county",
        "ownership",
        "facility_level",
        "verification_status",
        "is_active",
    )

    list_filter = (
        "county",
        "ownership",
        "facility_level",
        "verification_status",
        "is_active",
    )

    search_fields = (
        "name",
        "county",
        "sub_county",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )


@admin.register(FacilityRepresentativeAssignment)
class FacilityRepresentativeAssignmentAdmin(admin.ModelAdmin):
    list_display = (
        "representative",
        "facility",
        "is_active",
        "assigned_by",
        "assigned_at",
    )

    list_filter = (
        "is_active",
        "facility__county",
    )

    search_fields = (
        "representative__username",
        "representative__email",
        "facility__name",
    )

    readonly_fields = ("assigned_at",)