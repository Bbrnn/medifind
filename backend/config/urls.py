
from django.contrib import admin
from django.urls import path, include

from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)

from apps.core.views import health_check

urlpatterns = [
    # Django admin site
    path('admin/', admin.site.urls),

    # API health check endpoint
    path('api/v1/health/', health_check),

    # OpenAPI schema generation endpoint
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),

    #Interactive swagger documentation endpoint
    path(
        'api/docs/swagger/',
        SpectacularSwaggerView.as_view(url_name='schema'),
        name='swagger'
    ),

    #Redoc documentation endpoint
    path(
        'api/docs/redoc/',
        SpectacularRedocView.as_view(url_name='schema'),
        name='redoc'
    ),

    # Accounts app endpoints
    path("api/v1/auth/", include("apps.accounts.urls")),
]
