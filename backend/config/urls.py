from django.contrib import admin

from django.urls import path, include
from apps.core.views import health_check

from rest_framework import permissions

from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)




urlpatterns = [
    #Django administration panel
    path('admin/', admin.site.urls),

    # API health-check endpoint
    path('api/v1/health/', health_check),

    # API Documentation
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('swagger/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
    
    #Authentication and account-related endpoints
    path('api/v1/accounts/', include('apps.accounts.urls')),
]
