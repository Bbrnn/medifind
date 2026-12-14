from django.db import models
from django.contrib.auth.models import AbstractUser, UserManager
from django.core.validators import MinValueValidator, MaxValueValidator

# Accounts app models for MediFind.
# This includes the custom user model, patient profiles, and representative applications.
class CustomUserManager(UserManager):
    """
    Custom manager that assigns the administrator role
    when creating a Django superuser.
    """

    def create_superuser(self, username, email=None, password=None, **extra_fields):
        extra_fields.setdefault("role", "ADMIN")

        return super().create_superuser(
            username=username,
            email=email,
            password=password,
            **extra_fields,
        )


class User(AbstractUser):
    """
    Custom MediFind user model.

    All users authenticate through this model.
    Access to application features is determined by role
    and additional permissions.
    """

    class Role(models.TextChoices):
        PATIENT = "PATIENT", "Patient"
        REPRESENTATIVE = "REPRESENTATIVE", "Hospital Representative"
        ADMIN = "ADMIN", "Administrator"

    # Email addresses must be unique across MediFind accounts.
    email = models.EmailField(unique=True)
   
    # Contact number shared across all account types.
    phone_number = models.CharField(
    max_length=20,
    blank=True,
)

    # Determines the user's application-level role.
    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.PATIENT,
    )

    objects = CustomUserManager()

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"


class PatientProfile(models.Model):
    """
    Stores patient-specific preferences.

    A patient can have only one profile, while their
    preferred medical services and insurance preferences
    will be stored in separate related models.
    """

    class OwnershipPreference(models.TextChoices):
        PUBLIC = "PUBLIC", "Public"
        PRIVATE = "PRIVATE", "Private"
        ANY = "ANY", "Any"

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="patient_profile",
    )

    preferred_ownership = models.CharField(
        max_length=10,
        choices=OwnershipPreference.choices,
        default=OwnershipPreference.ANY,
    )

    preferred_distance_km = models.PositiveSmallIntegerField(
        default=10,
        validators=[
            MinValueValidator(1),
            MaxValueValidator(100),
        ],
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Patient profile: {self.user.username}"


class RepresentativeApplication(models.Model):
    """
    Stores applications submitted by hospital representatives.

    Applications are separate from facility assignments.
    Approval alone does not grant facility management access.
    """

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="representative_applications",
    )

    facility_name = models.CharField(max_length=255)
    facility_address = models.CharField(max_length=255)

    position = models.CharField(max_length=150)
    contact_phone = models.CharField(max_length=30)

    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING,
    )

    submitted_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    reviewed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_representative_applications",
    )

    review_notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-submitted_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["user"],
                condition=models.Q(status="PENDING"),
                name="unique_pending_rep_application_per_user",
            )
        ]

    def __str__(self):
        return f"{self.user.username} - {self.status}"
