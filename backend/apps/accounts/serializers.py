# Django password validation.
from django.contrib.auth.password_validation import validate_password

# Django REST Framework serializers.
from rest_framework import serializers

# Simple JWT authentication serializer.
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

# Invalidate expired tokens
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError, InvalidToken

# MediFind account models.
from .models import User, PatientProfile

class PatientRegistrationSerializer(serializers.ModelSerializer):
    # Accepts the password but never includes it in API responses.
    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password],
        style={"input_type": "password"},
    )

    # Used to confirm that the user entered the intended password correctly.
    confirm_password = serializers.CharField(
        write_only=True,
        required=True,
        style={"input_type": "password"},
    )

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "password",
            "confirm_password",
        ]

    # Check that both password fields contain the same value.
    def validate(self, attrs):
        if attrs["password"] != attrs["confirm_password"]:
            raise serializers.ValidationError({
                "password": "The passwords do not match."
            })

        return attrs

    # Create the patient account and its associated profile.
    def create(self, validated_data):
        # Remove the confirmation password because it is not a User model field.
        validated_data.pop("confirm_password")

        # Extract the raw password so create_user() can hash it securely.
        password = validated_data.pop("password")

        # Public registration always creates a PATIENT account.
        user = User.objects.create_user(
            password=password,
            role=User.Role.PATIENT,
            **validated_data,
        )

        # Every registered patient gets a profile automatically.
        PatientProfile.objects.create(user=user)

        return user



class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """
    Custom JWT login serializer.

    Allows users to authenticate using either their username
    or email address.
    """

    def validate(self, attrs):
        # Get the username or email supplied during login.
        username_or_email = attrs.get("username")

        # Check whether the user entered an email address.
        if "@" in username_or_email:
            # Search for an account matching the email address.
            matching_users = User.objects.filter(
                email__iexact=username_or_email
            )

            # Reject ambiguous email addresses.
            if matching_users.count() > 1:
                raise serializers.ValidationError(
                    "This email address is associated with multiple accounts."
                )

            # Convert the email address into the corresponding username.
            if matching_users.exists():
                attrs["username"] = matching_users.first().username

        # Let Simple JWT authenticate the credentials and generate tokens.
        return super().validate(attrs)


class UserProfileSerializer(serializers.ModelSerializer):
    """
    Returns basic information about the currently authenticated user.
    """

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "role",
        ]

        # Users can view their details but cannot change them through this serializer.
        read_only_fields = fields

class PatientProfileSerializer(serializers.ModelSerializer):
    """
    Allows patients to retrieve and update their matching preferences.
    """

    class Meta:
        model = PatientProfile
        fields = [
            "preferred_ownership",
            "preferred_distance_km",
            "created_at",
            "updated_at",
        ]

        # Timestamps are managed automatically by Django.
        read_only_fields = ["created_at", "updated_at"]

    def validate_preferred_distance_km(self, value):
        # Keep the patient's search radius within a sensible range.
        if not 1 <= value <= 100:
            raise serializers.ValidationError(
                "Preferred distance must be between 1 and 100 km."
            )
        return value


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    uid = serializers.CharField()
    token = serializers.CharField()
    password = serializers.CharField(
        write_only=True,
        validators=[validate_password],
        style={"input_type": "password"},
    )
    confirm_password = serializers.CharField(
        write_only=True,
        style={"input_type": "password"},
    )

    def validate(self, attrs):
        if attrs["password"] != attrs["confirm_password"]:
            raise serializers.ValidationError({
                "password": "The passwords do not match."
            })
        return attrs

class LogoutSerializer(serializers.Serializer):
    """
    Validates and blacklists a user's refresh token during logout.
    """

    refresh = serializers.CharField()

    def validate(self, attrs):
        try:
            # Convert the submitted refresh token into a token object.
            token = RefreshToken(attrs["refresh"])

            # Invalidate the refresh token.
            token.blacklist()

        except TokenError:
            raise serializers.ValidationError({
                "refresh": "The refresh token is invalid or has already been blacklisted."
            })

        return attrs