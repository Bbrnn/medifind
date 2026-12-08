from django.contrib import admin

from django.urls import path, include
from apps.core.views import health_check

urlpatterns = [
    #Django administration panel
    path('admin/', admin.site.urls),

    # API health-check endpoint
    path('api/v1/health/', health_check),

    #Authentication and account-related endpoints
    path('api/v1/accounts/', include('apps.accounts.urls')),
]
