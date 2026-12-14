from django.contrib.gis.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.conf import settings
from django.db.models import Q


class HealthcareFacility(models.Model):
    """
    Stores registered healthcare facility information.
    """

    class Ownership(models.TextChoices):
        PUBLIC = "PUBLIC", "Public"
        PRIVATE = "PRIVATE", "Private"
        FAITH_BASED = "FAITH_BASED", "Faith Based"
        NGO = "NGO", "Non-Governmental Organisation"
        OTHER = "OTHER", "Other"

    class FacilityLevel(models.TextChoices):
        LEVEL_1 = "1", "Level 1 - Community"
        LEVEL_2 = "2", "Level 2 - Dispensary"
        LEVEL_3 = "3", "Level 3 - Health Centre"
        LEVEL_4 = "4", "Level 4 - Primary Hospital"
        LEVEL_5 = "5", "Level 5 - Secondary Hospital"
        LEVEL_6 = "6", "Level 6 - Tertiary Hospital"

    class VerificationStatus(models.TextChoices):
        PENDING = "PENDING", "Pending Verification"
        VERIFIED = "VERIFIED", "Verified"
        REJECTED = "REJECTED", "Rejected"

    name = models.CharField(max_length=255)

    ownership = models.CharField(
        max_length=20,
        choices=Ownership.choices,
    )

    facility_level = models.CharField(
        max_length=2,
        choices=FacilityLevel.choices,
        blank=True,
    )

    # Basic location information.
    county = models.CharField(max_length=100)
    sub_county = models.CharField(max_length=100, blank=True)
    ward = models.CharField(max_length=100, blank=True)
    physical_address = models.CharField(max_length=255)

    # Geographic location for nearby-facility searches.
    location = models.PointField(
        geography=True,
        srid=4326,
        null=True,
        blank=True,
    )

    verification_status = models.CharField(
        max_length=15,
        choices=VerificationStatus.choices,
        default=VerificationStatus.PENDING,
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        indexes = [
            models.Index(fields=["county"]),
            models.Index(fields=["ownership"]),
            models.Index(fields=["verification_status"]),
        ]

    def __str__(self):
        return self.name



class FacilityRepresentativeAssignment(models.Model):
    """
    Links an authorised representative to a healthcare facility.

    A representative can manage multiple facilities.
    A facility can have multiple representatives.
    """

    facility = models.ForeignKey(
        HealthcareFacility,
        on_delete=models.PROTECT,
        related_name="representative_assignments",
    )

    representative = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="facility_assignments",
    )

    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="created_facility_assignments",
    )

    is_active = models.BooleanField(default=True)

    assigned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["facility", "representative"],
                condition=Q(is_active=True),
                name="unique_active_facility_representative",
            )
        ]

    def __str__(self):
        return (
            f"{self.representative.username} - "
            f"{self.facility.name}"
        )

    def clean(self):
        from django.core.exceptions import ValidationError

        if self.representative.role != "REPRESENTATIVE":
            raise ValidationError(
                "Only representative accounts can be assigned to facilities."
            )