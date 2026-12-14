from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework_simplejwt.serializers import TokenRefreshSerializer
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework.permissions import IsAuthenticated

from django.shortcuts import get_object_or_404
from django.conf import settings
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode
from rest_framework_simplejwt.token_blacklist.models import (
    OutstandingToken,
    BlacklistedToken,
)



from drf_spectacular.utils import extend_schema

from .serializers import (
    PatientRegistrationSerializer,
    PatientRegistrationResponseSerializer,
    MediFindTokenObtainPairSerializer,
    LogoutSerializer,
    PasswordResetRequestSerializer,
    PasswordResetConfirmSerializer,
    UserProfileSerializer,
    PatientProfileSerializer,
    RepresentativeApplicationSerializer,
    RepresentativeApplicationResponseSerializer,
)

from .models import User, PatientProfile

class PatientRegistrationView(generics.CreateAPIView):
    """
    Public endpoint for registering new patient accounts.
    """

    serializer_class = PatientRegistrationSerializer
    permission_classes = [permissions.AllowAny]

    @extend_schema(
        tags=["Authentication"],
        request=PatientRegistrationSerializer,
        responses={
            201: PatientRegistrationResponseSerializer,
        },
        auth=[],
        description="Register a new patient account.",
    )
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.save()

        return Response(
            {
                "id": user.id,
                "username": user.username,
                "first_name": user.first_name,
                "last_name": user.last_name,
                "email": user.email,
                "phone_number": user.phone_number,
                "role": user.role,
            },
            status=status.HTTP_201_CREATED,
        )

class MediFindTokenObtainPairView(TokenObtainPairView):
    """
    Authenticates MediFind users using username or email.
    Returns access and refresh JWT tokens.
    """

    serializer_class = MediFindTokenObtainPairSerializer

    @extend_schema(
        tags=["Authentication"],
        summary="User login",
        description=(
            "Authenticate using a username or email address "
            "and password. Returns JWT access and refresh tokens."
        ),
        auth=[],
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)

class MediFindTokenRefreshView(TokenRefreshView):
    """
    Refreshes an expired access token.

    With rotation enabled, a successful refresh also returns
    a new refresh token and blacklists the previous one.
    """

    serializer_class = TokenRefreshSerializer

    @extend_schema(
        tags=["Authentication"],
        summary="Refresh authentication tokens",
        description=(
            "Submit a valid refresh token to obtain a new access token "
            "and a rotated refresh token."
        ),
        auth=[],
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class LogoutView(APIView):
    """
    Blacklists the submitted refresh token during logout.
    """

    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Authentication"],
        summary="Logout user",
        description="Blacklists the submitted refresh token.",
        request=LogoutSerializer,
        responses={205: None},
        auth=[],
    )
    def post(self, request):
        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            # Blacklist the refresh token so it cannot be reused.
            token = RefreshToken(serializer.validated_data["refresh"])
            token.blacklist()

        except TokenError:
            return Response(
                {"detail": "Invalid or expired refresh token."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            {"detail": "Successfully logged out."},
            status=status.HTTP_205_RESET_CONTENT,
        )


class PasswordResetRequestView(APIView):
    """
    Sends a password-reset link without revealing whether
    an account exists for the submitted email address.
    """

    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Authentication"],
        summary="Request password reset",
        request=PasswordResetRequestSerializer,
        auth=[],
    )
    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"]

        user = User.objects.filter(
            email__iexact=email,
            is_active=True,
        ).first()

        if user:
            # Generate a user-specific reset identifier and token.
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = default_token_generator.make_token(user)

            reset_url = (
                f"{settings.FRONTEND_URL}/reset-password"
                f"?uid={uid}&token={token}"
            )

            send_mail(
                subject="Reset your MediFind password",
                message=(
                    f"Hello {user.first_name},\n\n"
                    f"Use the link below to reset your password:\n"
                    f"{reset_url}\n\n"
                    "If you did not request this, ignore this email."
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=False,
            )

        return Response(
            {
                "detail": (
                    "If an account exists with that email, "
                    "password-reset instructions will be sent."
                )
            },
            status=status.HTTP_200_OK,
        )


class PasswordResetConfirmView(APIView):
    """
    Validates a password-reset token and updates the user's password.
    """

    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Authentication"],
        summary="Confirm password reset",
        description=(
            "Validates the reset token and saves the user's new password."
        ),
        request=PasswordResetConfirmSerializer,
        responses={200: None},
        auth=[],
    )
    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        User = get_user_model()

        try:
            # Decode the user ID supplied in the reset link.
            uid = force_str(
                urlsafe_base64_decode(serializer.validated_data["uid"])
            )
            user = User.objects.get(pk=uid, is_active=True)

        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            return Response(
                {"detail": "Invalid or expired password-reset link."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Verify that the reset token belongs to this user.
        if not default_token_generator.check_token(
            user,
            serializer.validated_data["token"],
        ):
            return Response(
                {"detail": "Invalid or expired password-reset link."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        new_password = serializer.validated_data["new_password"]

        # Apply Django's configured password validators.
        try:
            validate_password(new_password, user=user)
        except ValidationError as error:
            return Response(
                {"new_password": list(error.messages)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Save the new password using Django's secure password hashing.
        user.set_password(new_password)
        user.save(update_fields=["password"])

        # Invalidate outstanding refresh tokens for this user.
        outstanding_tokens = OutstandingToken.objects.filter(user=user)

        for outstanding_token in outstanding_tokens:
            BlacklistedToken.objects.get_or_create(
                token=outstanding_token
            )

        return Response(
            {"detail": "Password has been reset successfully."},
            status=status.HTTP_200_OK,
        )


class CurrentUserView(APIView):
    """
    Retrieves and updates the currently authenticated user.
    """

    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=["Accounts"],
        summary="Get current user",
        responses=UserProfileSerializer,
    )
    def get(self, request):
        serializer = UserProfileSerializer(request.user)
        return Response(serializer.data)

    @extend_schema(
        tags=["Accounts"],
        summary="Update current user",
        request=UserProfileSerializer,
        responses=UserProfileSerializer,
    )
    def patch(self, request):
        serializer = UserProfileSerializer(
            request.user,
            data=request.data,
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(serializer.data)


class PatientProfileView(APIView):
    """
    Retrieves and updates the authenticated patient's profile.
    """

    permission_classes = [IsAuthenticated]

    def get_patient_profile(self, user):
        # Only patients can access patient-specific preferences.
        if user.role != User.Role.PATIENT:
            return None

        return get_object_or_404(
            PatientProfile,
            user=user,
        )

    @extend_schema(
        tags=["Accounts"],
        summary="Get patient profile",
        responses=PatientProfileSerializer,
    )
    def get(self, request):
        profile = self.get_patient_profile(request.user)

        if profile is None:
            return Response(
                {"detail": "This endpoint is for patient accounts only."},
                status=status.HTTP_403_FORBIDDEN,
            )

        serializer = PatientProfileSerializer(profile)
        return Response(serializer.data)

    @extend_schema(
        tags=["Accounts"],
        summary="Update patient profile",
        request=PatientProfileSerializer,
        responses=PatientProfileSerializer,
    )
    def patch(self, request):
        profile = self.get_patient_profile(request.user)

        if profile is None:
            return Response(
                {"detail": "This endpoint is for patient accounts only."},
                status=status.HTTP_403_FORBIDDEN,
            )

        serializer = PatientProfileSerializer(
            profile,
            data=request.data,
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(serializer.data)

#Hospital representative 

class RepresentativeApplicationView(APIView):
    """
    Public endpoint for hospital representative applications.

    Applicants cannot activate their own accounts.
    Administrator approval and facility assignment
    are required before facility management access.
    """

    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Representative Applications"],
        summary="Submit representative application",
        request=RepresentativeApplicationSerializer,
        responses={
            201: RepresentativeApplicationResponseSerializer,
        },
        auth=[],
    )
    def post(self, request):
        serializer = RepresentativeApplicationSerializer(
            data=request.data
        )
        serializer.is_valid(raise_exception=True)

        application = serializer.save()

        response_serializer = (
            RepresentativeApplicationResponseSerializer(application)
        )

        return Response(
            {
                "detail": (
                    "Your representative application has been submitted. "
                    "Your account will remain inactive until approval."
                ),
                "application": response_serializer.data,
            },
            status=status.HTTP_201_CREATED,
        )
