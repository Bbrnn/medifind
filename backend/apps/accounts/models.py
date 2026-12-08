from django.contrib.auth.models import AbstractUser
from django.db import models

# Create your models here.
class User(AbstractUser):

    class Role(models.TextChoices):
        PATIENT = 'PATIENT', 'Patient'
        REPRESENTATIVE = 'REPRESENTATIVE', 'Hospital Representative'
        ADMIN = "ADMIN", "Administrator"

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.PATIENT,
    )
    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

#Patient profile model
class PatientProfile(models.Model):

    user = models.OneToOneField(
        User, 
        on_delete=models.CASCADE, 
        related_name='patient_profile'
    )

    preferred_ownership = models.CharField(
        max_length=20,
        choices=[
            ('PUBLIC', 'Public'),
            ('PRIVATE', 'Private'),
            ('ANY', 'No preference'),
        ],
        default='ANY'
    )

    preferred_distance_km = models.PositiveIntegerField(
        default=10
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username}'s profile"

    
