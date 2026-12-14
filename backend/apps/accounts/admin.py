from django.contrib import admin
from django import forms
from django.contrib.admin import helpers
from django.contrib import admin, messages
from django.db import transaction
from django.utils import timezone

from .models import User, PatientProfile, RepresentativeApplication
from apps.facilities.models import (
    HealthcareFacility,
    FacilityRepresentativeAssignment,
)


# --------------------------------------------------
# Representative application review form
# --------------------------------------------------

class RepresentativeApplicationActionForm(helpers.ActionForm):
    """
    Additional fields displayed when an administrator
    selects a representative application action.
    """

    facility = forms.ModelChoiceField(
        queryset=HealthcareFacility.objects.filter(
            verification_status="VERIFIED",
            is_active=True,
        ),
        required=False,
        help_text="Required when approving an application.",
    )

    review_notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={"rows": 3}),
        help_text="Optional administrator review notes.",
    )


# --------------------------------------------------
# Representative application administration
# --------------------------------------------------

@admin.register(RepresentativeApplication)
class RepresentativeApplicationAdmin(admin.ModelAdmin):

    list_display = (
        "user",
        "facility_name",
        "position",
        "status",
        "submitted_at",
        "reviewed_by",
    )

    list_filter = (
        "status",
        "submitted_at",
    )

    search_fields = (
        "user__username",
        "user__email",
        "facility_name",
        "facility_address",
    )

    readonly_fields = (
        "user",
        "facility_name",
        "facility_address",
        "position",
        "contact_phone",
        "status",
        "submitted_at",
        "reviewed_at",
        "reviewed_by",
        "review_notes",
    )

    action_form = RepresentativeApplicationActionForm

    actions = [
        "approve_application",
        "reject_application",
    ]

    # --------------------------------------------------
    # Approve application
    # --------------------------------------------------

    @admin.action(description="Approve selected application")
    def approve_application(self, request, queryset):

        # Require exactly one application per approval action.
        if queryset.count() != 1:
            self.message_user(
                request,
                "Please select exactly one application to approve.",
                level=messages.ERROR,
            )
            return

        application = queryset.first()

        if application.status != RepresentativeApplication.Status.PENDING:
            self.message_user(
                request,
                "Only pending applications can be approved.",
                level=messages.ERROR,
            )
            return

        facility_id = request.POST.get("facility")
        review_notes = request.POST.get("review_notes", "")

        if not facility_id:
            self.message_user(
                request,
                "Select a verified facility before approving.",
                level=messages.ERROR,
            )
            return

        try:
            with transaction.atomic():

                # Lock the application and user during approval.
                application = (
                    RepresentativeApplication.objects
                    .select_for_update()
                    .get(pk=application.pk)
                )

                user = (
                    User.objects
                    .select_for_update()
                    .get(pk=application.user_id)
                )

                facility = HealthcareFacility.objects.get(
                    pk=facility_id,
                    verification_status="VERIFIED",
                    is_active=True,
                )

                # Recheck status to prevent duplicate approval.
                if application.status != RepresentativeApplication.Status.PENDING:
                    raise ValueError(
                        "This application has already been reviewed."
                    )

                if user.role != User.Role.REPRESENTATIVE:
                    raise ValueError(
                        "The applicant does not have a representative role."
                    )

                # Do not silently reuse an existing assignment.
                existing_assignment = (
                    FacilityRepresentativeAssignment.objects.filter(
                        representative=user,
                        facility=facility,
                        is_active=True,
                    ).exists()
                )

                if existing_assignment:
                    raise ValueError(
                        "This representative already has an active assignment."
                    )

                # Create the authorised facility assignment.
                FacilityRepresentativeAssignment.objects.create(
                    representative=user,
                    facility=facility,
                    assigned_by=request.user,
                )

                # Record the application decision.
                application.status = RepresentativeApplication.Status.APPROVED
                application.reviewed_by = request.user
                application.reviewed_at = timezone.now()
                application.review_notes = review_notes
                application.save(
                    update_fields=[
                        "status",
                        "reviewed_by",
                        "reviewed_at",
                        "review_notes",
                    ]
                )

                # Activate the representative account.
                user.is_active = True
                user.save(update_fields=["is_active"])

        except (
            HealthcareFacility.DoesNotExist,
            User.DoesNotExist,
            RepresentativeApplication.DoesNotExist,
            ValueError,
        ) as error:

            self.message_user(
                request,
                str(error),
                level=messages.ERROR,
            )
            return

        self.message_user(
            request,
            "Application approved. Representative assigned and account activated.",
            level=messages.SUCCESS,
        )

    # --------------------------------------------------
    # Reject application
    # --------------------------------------------------

    @admin.action(description="Reject selected applications")
    def reject_application(self, request, queryset):

        review_notes = request.POST.get("review_notes", "")

        with transaction.atomic():

            pending_applications = queryset.filter(
                status=RepresentativeApplication.Status.PENDING
            )

            rejected_count = 0

            for application in pending_applications.select_for_update():

                application.status = RepresentativeApplication.Status.REJECTED
                application.reviewed_by = request.user
                application.reviewed_at = timezone.now()
                application.review_notes = review_notes

                application.save(
                    update_fields=[
                        "status",
                        "reviewed_by",
                        "reviewed_at",
                        "review_notes",
                    ]
                )

                rejected_count += 1

        self.message_user(
            request,
            f"{rejected_count} application(s) rejected.",
            level=messages.SUCCESS,
        )


# --------------------------------------------------
# Patient profile administration
# --------------------------------------------------

@admin.register(PatientProfile)
class PatientProfileAdmin(admin.ModelAdmin):

    list_display = (
        "user",
        "preferred_ownership",
        "preferred_distance_km",
        "created_at",
    )

    search_fields = (
        "user__username",
        "user__email",
    )

    list_filter = (
        "preferred_ownership",
    )


# --------------------------------------------------
# User administration
# --------------------------------------------------

@admin.register(User)
class UserAdmin(admin.ModelAdmin):

    list_display = (
        "username",
        "email",
        "first_name",
        "last_name",
        "role",
        "is_active",
        "is_staff",
    )

    list_filter = (
        "role",
        "is_active",
        "is_staff",
    )

    search_fields = (
        "username",
        "email",
        "first_name",
        "last_name",
    )

    readonly_fields = (
        "last_login",
        "date_joined",
    )