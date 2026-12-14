from django.urls import path

from .views import (
    PatientRegistrationView,
    MediFindTokenObtainPairView,
    MediFindTokenRefreshView, 
    LogoutView,
    PasswordResetRequestView,
    PasswordResetConfirmView,
    CurrentUserView,
    PatientProfileView,
    RepresentativeApplicationView,
    
)


urlpatterns = [
    path(
        "patients/register/",
        PatientRegistrationView.as_view(),
        name="patient-registration",
    ),

    path(
        "login/",
        MediFindTokenObtainPairView.as_view(),
        name="token-obtain-pair",
    ),

    path(
        "token/refresh/",
        MediFindTokenRefreshView.as_view(),
        name="token-refresh",
    ),

    path(
        "logout/",
        LogoutView.as_view(),
        name="logout",
    ),

    path(
    "password-reset/",
    PasswordResetRequestView.as_view(),
    name="password-reset",
    ),

    path(
    "password-reset/confirm/",
    PasswordResetConfirmView.as_view(),
    name="password-reset-confirm",
    ),

    path("me/", CurrentUserView.as_view(), name="current-user"),

    path(
    "patients/me/profile/",
    PatientProfileView.as_view(),
    name="patient-profile",
    ),

    path(
    "representatives/apply/",
    RepresentativeApplicationView.as_view(),
    name="representative-apply",
),
]