
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from rest_framework_simplejwt.views import TokenObtainPairView

from .serializers import (
    PatientRegistrationSerializer,
    CustomTokenObtainPairSerializer,
    UserProfileSerializer,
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


class CurrentUserView(APIView):
    """
    Returns information about the currently authenticated user.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):
        # Retrieve the authenticated user's information.
        serializer = UserProfileSerializer(request.user)

        return Response(serializer.data)
