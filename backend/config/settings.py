import os
from decouple import config
from pathlib import Path
from dotenv import load_dotenv
from datetime import timedelta



# Load environment variables from the backend directory.
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/

# SECURITY WARNING: keep the secret key used in production secret!
# Security and environment configuration.
SECRET_KEY = os.getenv("SECRET_KEY")
DEBUG = os.getenv("DEBUG", "False").lower() == "true"

ALLOWED_HOSTS = os.getenv(
    "ALLOWED_HOSTS",
    "127.0.0.1,localhost"
).split(",")

# Application definition

INSTALLED_APPS = [
    #Django apps
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.gis', # GIS support

    #Third-party apps
    'rest_framework',
    "rest_framework_simplejwt.token_blacklist",
    'drf_spectacular', # Swagger API documentation
    'corsheaders', # Cross-Origin Resource Sharing support

    #Medifind apps
    'apps.core.apps.CoreConfig',
    'apps.accounts.apps.AccountsConfig',
    'apps.facilities.apps.FacilitiesConfig',
    'apps.services.apps.ServicesConfig',
    'apps.operations.apps.OperationsConfig',
    'apps.insurance.apps.InsuranceConfig',
    'apps.integrations.apps.IntegrationsConfig',
    'apps.recommendations.apps.RecommendationsConfig',
]

# Use the custom MediFind user model.
AUTH_USER_MODEL = "accounts.User"

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'


# Database
# https://docs.djangoproject.com/en/5.2/ref/settings/#databases

# PostgreSQL database with PostGIS spatial support.
DATABASES = {
    'default': {
        'ENGINE': 'django.contrib.gis.db.backends.postgis',
        'NAME': os.getenv('DB_NAME'),
        'USER': os.getenv('DB_USER'),
        'PASSWORD': os.getenv('DB_PASSWORD'),
        'HOST': os.getenv('DB_HOST', '127.0.0.1'),
        'PORT': os.getenv('DB_PORT', '5432'),
    }
}


# Password validation
# https://docs.djangoproject.com/en/5.2/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# Internationalization
# https://docs.djangoproject.com/en/5.2/topics/i18n/

LANGUAGE_CODE = 'en-us'

TIME_ZONE = 'UTC'

USE_I18N = True

USE_TZ = True


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/5.2/howto/static-files/

STATIC_URL = 'static/'

# Default primary key field type
# https://docs.djangoproject.com/en/5.2/ref/settings/#default-auto-field

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
]


# Django REST Framework configuration.
REST_FRAMEWORK = {
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",

    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
}

# API documentation configuration.
SPECTACULAR_SETTINGS = {
    "TITLE": "MediFind API",
    "DESCRIPTION": """
    MediFind is a healthcare facility discovery and recommendation platform.

    The API supports:
    - Patient registration and authentication
    - Hospital discovery and search
    - Healthcare facility information
    - Medical services
    - Insurance information
    - Personalised hospital recommendations
    - Hospital representative management
    """,
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
}


# JWT authentication and token security settings.
SIMPLE_JWT = {
    # Access tokens expire after five minutes.
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=5),

    # Refresh tokens expire after one day.
    "REFRESH_TOKEN_LIFETIME": timedelta(days=1),

    # Issue a new refresh token whenever an old one is used.
    "ROTATE_REFRESH_TOKENS": True,

    # Blacklist the old refresh token after rotation.
    "BLACKLIST_AFTER_ROTATION": True,

    # Use the configured Django SECRET_KEY for signing.
    "ALGORITHM": "HS256",

    # Include the user's ID in the token.
    "USER_ID_FIELD": "id",
    "USER_ID_CLAIM": "user_id",

    # Standard Authorization header.
    "AUTH_HEADER_TYPES": ("Bearer",),
}



#Password reset

# Frontend URL used for password-reset links.
FRONTEND_URL = config("FRONTEND_URL")

# Email configuration.
EMAIL_BACKEND = config("EMAIL_BACKEND")
EMAIL_HOST = config("EMAIL_HOST")
EMAIL_PORT = config("EMAIL_PORT", cast=int)

EMAIL_USE_TLS = config("EMAIL_USE_TLS", cast=bool)
EMAIL_USE_SSL = config("EMAIL_USE_SSL", cast=bool)

EMAIL_HOST_USER = config("EMAIL_HOST_USER")
EMAIL_HOST_PASSWORD = config("EMAIL_HOST_PASSWORD")

DEFAULT_FROM_EMAIL = config("DEFAULT_FROM_EMAIL")