
from django.urls import path

from rest_framework_simplejwt.views import TokenBlacklistView, TokenRefreshView
from .serializers import PatientProfileSerializer

from .views import (
    PatientRegistrationView,
    CustomTokenObtainPairView,
    CurrentUserView,
    PasswordResetRequestView,
    PasswordResetConfirmView,
    PatientProfileView,
    LogoutView,
)


urlpatterns = [
    # Register a new patient account.
    path(
        "register/",
        PatientRegistrationView.as_view(),
        name="patient-register",
    ),

    # Log in and obtain JWT tokens.
    path(
        "login/",
        CustomTokenObtainPairView.as_view(),
        name="token-obtain-pair",
    ),

    # Log out by blacklisting the submitted refresh token.
    path(
        "logout/",
        LogoutView.as_view(),
        name="logout",
    ),

    # Refresh an expired access token.
    path(
        "token/refresh/",
        TokenRefreshView.as_view(),
        name="token-refresh",
    ),

    # Retrieve the currently authenticated user's details.
    path(
        "me/",
        CurrentUserView.as_view(),
        name="current-user",
    ),

    # Request a password reset email.
    path(
        "password-reset/",
        PasswordResetRequestView.as_view(),
        name="password-reset",
    ),

    # Set a new password using the UID and token from the reset email.
    path(
        "password-reset/confirm/",
        PasswordResetConfirmView.as_view(),
        name="password-reset-confirm",
    ),
    # Set profile
    path(
        "profile/",
        PatientProfileView.as_view(),
        name="patient-profile",
    ),
]
