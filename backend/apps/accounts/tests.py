from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken


class LogoutTests(APITestCase):
    def test_logout_blacklists_refresh_token(self):
        user = get_user_model().objects.create_user(
            username="logout-test-user",
            password="test-password",
        )
        refresh_token = str(RefreshToken.for_user(user))

        logout_response = self.client.post(
            "/api/v1/accounts/logout/",
            {"refresh": refresh_token},
            format="json",
        )

        self.assertEqual(logout_response.status_code, status.HTTP_200_OK)

        refresh_response = self.client.post(
            "/api/v1/accounts/token/refresh/",
            {"refresh": refresh_token},
            format="json",
        )
        self.assertEqual(refresh_response.status_code, status.HTTP_401_UNAUTHORIZED)
