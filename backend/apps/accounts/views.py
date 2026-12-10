from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from rest_framework_simplejwt.views import TokenObtainPairView
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.core.exceptions import ValidationError
from django.contrib.auth.password_validation import validate_password
from .models import User, PatientProfile

from drf_spectacular.utils import extend_schema, inline_serializer
from drf_spectacular.types import OpenApiTypes

from .serializers import (
    PatientRegistrationSerializer,
    CustomTokenObtainPairSerializer,
    UserProfileSerializer,
    PasswordResetRequestSerializer,
    PasswordResetConfirmSerializer,
    PatientProfileSerializer,
    LogoutSerializer,
)


class PatientRegistrationView(generics.CreateAPIView):
    """
    Public endpoint for registering new MediFind patients.
    """

    serializer_class = PatientRegistrationSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        # Validate the submitted registration details.
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Create the patient account and associated profile.
        user = serializer.save()

        # Return the newly created account details.
        return Response(
            {
                "message": "Patient account created successfully.",
                "user": {
                    "id": user.id,
                    "username": user.username,
                    "email": user.email,
                    "role": user.role,
                },
            },
            status=status.HTTP_201_CREATED,
        )


class CustomTokenObtainPairView(TokenObtainPairView):
    """
    Authenticates users and returns JWT access and refresh tokens.
    """

    serializer_class = CustomTokenObtainPairSerializer

@extend_schema(
    responses={200: UserProfileSerializer},  
)
class CurrentUserView(APIView):
    """
    Returns information about the currently authenticated user.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):
        # Retrieve the authenticated user's information.
        serializer = UserProfileSerializer(request.user)

        return Response(serializer.data)


class PasswordResetRequestView(APIView):
    permission_classes = [AllowAny]
    serializer_class = PasswordResetRequestSerializer

    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"]
        users = get_user_model().objects.filter(
            email__iexact=email,
            is_active=True,
        )

        if users.count() == 1:
            user = users.first()
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = default_token_generator.make_token(user)
            frontend_url = getattr(settings, "FRONTEND_URL", "http://localhost:3000")
            reset_url = f"{frontend_url.rstrip('/')}/reset-password/{uid}/{token}/"

            send_mail(
                subject="Reset your MediFind password",
                message=f"Use this link to reset your password:\n{reset_url}",
                from_email=getattr(settings, "DEFAULT_FROM_EMAIL", None),
                recipient_list=[user.email],
            )

        # The same response is returned whether or not the email exists.
        return Response(
            {"message": "If that email is registered, a password reset link has been sent."}
        )


class PasswordResetConfirmView(APIView):
    permission_classes = [AllowAny]
    serializer_class = PasswordResetConfirmSerializer

    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            uid = force_str(
                urlsafe_base64_decode(serializer.validated_data["uid"])
            )
            user = get_user_model().objects.get(pk=uid)
        except (TypeError, ValueError, OverflowError, get_user_model().DoesNotExist):
            return Response(
                {"detail": "The password reset link is invalid."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        token = serializer.validated_data["token"]
        if not user.is_active or not default_token_generator.check_token(user, token):
            return Response(
                {"detail": "The password reset link is invalid or has expired."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        password = serializer.validated_data["password"]
        try:
            validate_password(password, user)
        except ValidationError as exc:
            return Response(
                {"password": list(exc.messages)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user.set_password(password)
        user.save(update_fields=["password"])

        return Response({"message": "Password reset successfully."})

@extend_schema(
    responses={200: PatientProfileSerializer},
    request=PatientProfileSerializer,  # for PATCH
)
class PatientProfileView(APIView):
    """
    Allows authenticated patients to retrieve and update their profiles.
    """

    permission_classes = [IsAuthenticated]

    def get_patient_profile(self, request):
        # Only patient accounts can access this endpoint.
        if request.user.role != User.Role.PATIENT:
            return None

        # Retrieve the profile belonging to the logged-in patient.
        try:
            return request.user.patient_profile
        except PatientProfile.DoesNotExist:
            return None

    def get(self, request):
        # Retrieve the patient's profile.
        profile = self.get_patient_profile(request)

        if profile is None:
            return Response(
                {"detail": "Patient profile not found or access denied."},
                status=status.HTTP_404_NOT_FOUND,
            )

        # Return the patient's preferences.
        serializer = PatientProfileSerializer(profile)
        return Response(serializer.data)

    def patch(self, request):
        # Retrieve the patient's profile.
        profile = self.get_patient_profile(request)

        if profile is None:
            return Response(
                {"detail": "Patient profile not found or access denied."},
                status=status.HTTP_404_NOT_FOUND,
            )

        # Update only the fields submitted by the patient.
        serializer = PatientProfileSerializer(
            profile,
            data=request.data,
            partial=True,
        )

        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(serializer.data)

class LogoutView(APIView):
    """
    Logs out an authenticated user by blacklisting their refresh token.
    """

    permission_classes = [IsAuthenticated]

    def post(self, request):
        # Validate the submitted refresh token.
        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        return Response(
            {"message": "Logout successful."},
            status=status.HTTP_200_OK,
        )