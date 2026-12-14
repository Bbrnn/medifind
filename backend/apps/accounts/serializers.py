
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.db import transaction
from django.contrib.auth import authenticate, get_user_model
from django.db.models import Q

from rest_framework import serializers
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer


from .models import User, PatientProfile, RepresentativeApplication


User = get_user_model()


class PatientRegistrationSerializer(serializers.ModelSerializer):
    """
    Validates patient registration data and creates:
    1. A patient User account.
    2. Its associated PatientProfile.
    """
    first_name = serializers.CharField(required=True, max_length=150)
    last_name = serializers.CharField(required=True, max_length=150)

    # Password fields must never be returned in API responses.
    password = serializers.CharField(
        write_only=True,
        required=True,
        style={"input_type": "password"},
    )

    confirm_password = serializers.CharField(
        write_only=True,
        required=True,
        style={"input_type": "password"},
    )

    # Required for new registrations, although optional in the model.
    phone_number = serializers.CharField(
        required=True,
        max_length=20,
    )

    class Meta:
        model = User
        fields = [
            "first_name",
            "last_name",
            "username",
            "email",
            "phone_number",
            "password",
            "confirm_password",
        ]

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError(
                "An account with this email already exists."
            )
        return value

    def validate_username(self, value):
        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError(
                "This username is already taken."
            )
        return value

    def validate_password(self, value):
        validate_password(value)
        return value

    def validate(self, attrs):
        if attrs["password"] != attrs["confirm_password"]:
            raise serializers.ValidationError({
                "confirm_password": "The passwords do not match."
            })

        return attrs

    @transaction.atomic
    def create(self, validated_data):
        validated_data.pop("confirm_password")
        password = validated_data.pop("password")

        user = User.objects.create_user(
            password=password,
            role=User.Role.PATIENT,
            **validated_data,
        )

        PatientProfile.objects.create(user=user)

        return user


class PatientRegistrationResponseSerializer(serializers.Serializer):
    """
    Defines the safe response returned after patient registration.
    """

    id = serializers.IntegerField()
    username = serializers.CharField()
    first_name = serializers.CharField()
    last_name = serializers.CharField()
    email = serializers.EmailField()
    phone_number = serializers.CharField()
    role = serializers.CharField()


class MediFindTokenObtainPairSerializer(TokenObtainPairSerializer):
    """
    Authenticates users using either their username or email address.

    Returns JWT access and refresh tokens after successful authentication.
    """

    username = serializers.CharField(
        required=True,
        write_only=True,
    )

    def validate(self, attrs):
        login_value = attrs.get("username")
        password = attrs.get("password")

        User = get_user_model()

        # Find the account using either username or email.
        user = User.objects.filter(
            username__iexact=login_value
        ).first()

        if user is None:
            user = User.objects.filter(
                email__iexact=identifier
            ).first()

        # Authenticate using the actual username.
        authenticated_user = None

        if user is not None:
            authenticated_user = authenticate(
                request=self.context.get("request"),
                username=user.get_username(),
                password=password,
            )

        # Use a generic error to avoid revealing whether an account exists.
        if authenticated_user is None:
            raise AuthenticationFailed(
                "Invalid login credentials."
            )

        self.user = authenticated_user

        # Generate the refresh token.
        refresh = self.get_token(self.user)

        # Include the user's role in the token claims.
        refresh["role"] = self.user.role

        return {
            "refresh": str(refresh),
            "access": str(refresh.access_token),
        }

class LogoutSerializer(serializers.Serializer):
    """
    Accepts a refresh token to invalidate during logout.
    """

    refresh = serializers.CharField()


class PasswordResetRequestSerializer(serializers.Serializer):
    """
    Accepts the email address associated with an account.
    """

    email = serializers.EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    """
    Validates the password-reset confirmation details.
    """

    uid = serializers.CharField()
    token = serializers.CharField()
    new_password = serializers.CharField(
        write_only=True,
        min_length=8,
    )
    confirm_password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        # Ensure both password entries match.
        if attrs["new_password"] != attrs["confirm_password"]:
            raise serializers.ValidationError({
                "confirm_password": "Passwords do not match."
            })

        return attrs



class UserProfileSerializer(serializers.ModelSerializer):
    """
    Exposes the authenticated user's account information.

    Users can update personal details but cannot change
    their role or account privileges.
    """

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "first_name",
            "last_name",
            "email",
            "phone_number",
            "role",
        ]

        # These fields cannot be changed through this serializer.
        read_only_fields = [
            "id",
            "username",
            "role",
        ]

    def validate_email(self, value):
        # Prevent duplicate email addresses, ignoring letter case.
        email = value.strip()

        existing_user = User.objects.filter(
            email__iexact=email
        ).exclude(pk=self.instance.pk)

        if existing_user.exists():
            raise serializers.ValidationError(
                "This email address is already in use."
            )

        return email


class PatientProfileSerializer(serializers.ModelSerializer):
    """
    Handles patient-specific preferences.
    """

    class Meta:
        model = PatientProfile
        fields = [
            "preferred_ownership",
            "preferred_distance_km",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "created_at",
            "updated_at",
        ]

    def validate_preferred_distance_km(self, value):
        # Keep patient search distance within the supported range.
        if not 1 <= value <= 100:
            raise serializers.ValidationError(
                "Preferred distance must be between 1 and 100 km."
            )

        return value


#Hospital representative application serializer
class RepresentativeApplicationSerializer(serializers.Serializer):
    """
    Registers a new representative applicant and creates
    a pending representative application.

    Accounts remain inactive until administrator approval.
    """

    # Personal account details.
    first_name = serializers.CharField(max_length=150)
    last_name = serializers.CharField(max_length=150)
    username = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    phone_number = serializers.CharField(max_length=20)

    password = serializers.CharField(
        write_only=True,
        validators=[validate_password],
    )
    confirm_password = serializers.CharField(write_only=True)

    # Hospital and employment details.
    facility_name = serializers.CharField(max_length=255)
    facility_address = serializers.CharField(max_length=255)
    position = serializers.CharField(max_length=150)
    contact_phone = serializers.CharField(max_length=30)

    def validate_username(self, value):
        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError(
                "This username is already taken."
            )
        return value

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError(
                "An account with this email already exists."
            )
        return value

    def validate(self, attrs):
        if attrs["password"] != attrs["confirm_password"]:
            raise serializers.ValidationError({
                "confirm_password": "Passwords do not match."
            })

        return attrs

    @transaction.atomic
    def create(self, validated_data):
        # Remove confirmation field; it is not stored.
        validated_data.pop("confirm_password")

        password = validated_data.pop("password")

        # Extract hospital application details.
        facility_name = validated_data.pop("facility_name")
        facility_address = validated_data.pop("facility_address")
        position = validated_data.pop("position")
        contact_phone = validated_data.pop("contact_phone")

        # Create an inactive representative account.
        user = User.objects.create_user(
            password=password,
            role=User.Role.REPRESENTATIVE,
            is_active=False,
            **validated_data,
        )

        # Create the pending application.
        application = RepresentativeApplication.objects.create(
            user=user,
            facility_name=facility_name,
            facility_address=facility_address,
            position=position,
            contact_phone=contact_phone,
        )

        return application


class RepresentativeApplicationResponseSerializer(serializers.ModelSerializer):
    """
    Returns basic confirmation details after submission.
    """

    class Meta:
        model = RepresentativeApplication
        fields = [
            "id",
            "facility_name",
            "status",
            "submitted_at",
        ]