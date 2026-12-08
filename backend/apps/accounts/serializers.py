from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import User, PatientProfile
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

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

