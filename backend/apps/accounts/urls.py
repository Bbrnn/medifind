
from django.urls import path

from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    PatientRegistrationView,
    CustomTokenObtainPairView,
    CurrentUserView,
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
]
