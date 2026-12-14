from pathlib import Path
from decouple import config, Csv
from datetime import timedelta
import dj_database_url
from django.core.exceptions import ImproperlyConfigured
from config.monitoring import initialise_sentry

initialise_sentry()


# --------------------------------------------------
# BASE DIRECTORY
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent


# --------------------------------------------------
# TEST FIXTURES
# --------------------------------------------------

FIXTURE_DIRS = [
    BASE_DIR / "apps" / "catalog" / "tests" / "fixtures",
]


# --------------------------------------------------
# SECURITY AND ENVIRONMENT VARIABLES
# --------------------------------------------------

SECRET_KEY = config("DJANGO_SECRET_KEY")

DEBUG = config("DJANGO_DEBUG", default=False, cast=bool)

ALLOWED_HOSTS = config(
    "ALLOWED_HOSTS",
    default="127.0.0.1,localhost",
    cast=Csv()
)

CSRF_TRUSTED_ORIGINS = config(
    "CSRF_TRUSTED_ORIGINS",
    default="http://localhost:5173,http://127.0.0.1:5173",
    cast=Csv(),
)


# --------------------------------------------------
# CLOUDINARY CONFIGURATION
# --------------------------------------------------

CLOUDINARY_URL = config(
    "CLOUDINARY_URL",
    default="",
).strip()

CLOUDINARY_CLOUD_NAME = config(
    "CLOUDINARY_CLOUD_NAME",
    default="",
).strip()

CLOUDINARY_API_KEY = config(
    "CLOUDINARY_API_KEY",
    default="",
).strip()

CLOUDINARY_API_SECRET = config(
    "CLOUDINARY_API_SECRET",
    default="",
).strip()

USE_CLOUDINARY_STORAGE = bool(
    CLOUDINARY_URL
    or (
        CLOUDINARY_CLOUD_NAME
        and CLOUDINARY_API_KEY
        and CLOUDINARY_API_SECRET
    )
)


# --------------------------------------------------
# INSTALLED APPLICATIONS
# --------------------------------------------------

INSTALLED_APPS = [
    # Django applications
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    # Third-party applications
    "rest_framework",
    "rest_framework_simplejwt.token_blacklist",
    "corsheaders",
    "django_filters",
    "axes",

    # Local applications
    "apps.core.apps.CoreConfig",
    "apps.accounts.apps.AccountsConfig",
    "apps.catalog.apps.CatalogConfig",
    "apps.cart.apps.CartConfig",
    "apps.loyalty.apps.LoyaltyConfig",
    "apps.orders.apps.OrdersConfig",
    "apps.payments.apps.PaymentsConfig",
    "apps.returns.apps.ReturnsConfig",
    "apps.reviews.apps.ReviewsConfig",
    "apps.admin_dashboard.apps.AdminDashboardConfig",
    "apps.analytics.apps.AnalyticsConfig",
    "apps.consultations.apps.ConsultationsConfig",
    "apps.editorial.apps.EditorialConfig",
]

if USE_CLOUDINARY_STORAGE:
    INSTALLED_APPS += [
        "cloudinary_storage",
        "cloudinary",
    ]


# --------------------------------------------------
# BUSINESS CONFIGURATION
# --------------------------------------------------

LOW_STOCK_THRESHOLD = config(
    "LOW_STOCK_THRESHOLD",
    default=5,
    cast=int,
)

AUTH_USER_MODEL = "accounts.User"

FREE_DELIVERY_THRESHOLD = 100000

GIFT_WRAP_FEE = 2000

RETURN_WINDOW_DAYS = 14

LOYALTY_POINTS_PER_NAIRA = 0.001
LOYALTY_POINT_VALUE_NGN = 10
LOYALTY_MAX_REDEMPTION_PERCENT = 20


# --------------------------------------------------
# ABANDONED CART CONFIGURATION
# --------------------------------------------------

ABANDONMENT_MINUTES = config(
    "ABANDONMENT_MINUTES",
    default=60,
    cast=int
)

RECOVERY_FIRST_REMINDER_HOURS = config(
    "RECOVERY_FIRST_REMINDER_HOURS",
    default=1,
    cast=int
)

RECOVERY_SECOND_REMINDER_HOURS = config(
    "RECOVERY_SECOND_REMINDER_HOURS",
    default=24,
    cast=int
)

RECOVERY_EXPIRY_DAYS = config(
    "RECOVERY_EXPIRY_DAYS",
    default=7,
    cast=int
)


# --------------------------------------------------
# EMAIL CONFIGURATION
# --------------------------------------------------

EMAIL_BACKEND = config(
    "EMAIL_BACKEND",
    default="django.core.mail.backends.smtp.EmailBackend",
)

EMAIL_HOST = config("EMAIL_HOST", default="smtp.resend.com")
EMAIL_PORT = config("EMAIL_PORT", default=465, cast=int)
EMAIL_USE_SSL = config("EMAIL_USE_SSL", default=True, cast=bool)
EMAIL_USE_TLS = config("EMAIL_USE_TLS", default=False, cast=bool)
EMAIL_HOST_USER = config("EMAIL_HOST_USER", default="resend")
EMAIL_HOST_PASSWORD = config("EMAIL_HOST_PASSWORD", default="")

DEFAULT_FROM_EMAIL = config(
    "DEFAULT_FROM_EMAIL",
    default="LuxeLane Boutique <onboarding@resend.dev>",
)

SUPPORT_EMAIL = config(
    "SUPPORT_EMAIL",
    default=DEFAULT_FROM_EMAIL
)

EMAIL_TIMEOUT = config("EMAIL_TIMEOUT", default=20, cast=int)


# --------------------------------------------------
# DELIVERY CONFIGURATION
# --------------------------------------------------

STANDARD_DELIVERY_FEE = 2500
EXPRESS_DELIVERY_FEE = 5000
STORE_PICKUP_FEE = 0

STANDARD_DELIVERY_MIN_DAYS = 3
STANDARD_DELIVERY_MAX_DAYS = 5
EXPRESS_DELIVERY_MIN_DAYS = 1
EXPRESS_DELIVERY_MAX_DAYS = 2


# --------------------------------------------------
# PAYMENT CONFIGURATION
# --------------------------------------------------

PAYSTACK_SECRET_KEY = config("PAYSTACK_SECRET_KEY", default="")
PAYSTACK_PUBLIC_KEY = config("PAYSTACK_PUBLIC_KEY", default="")
PAYSTACK_WEBHOOK_SECRET = config("PAYSTACK_WEBHOOK_SECRET", default="")

PAYSTACK_BASE_URL = config(
    "PAYSTACK_BASE_URL",
    default="https://api.paystack.co"
)

FRONTEND_URL = config(
    "FRONTEND_URL",
    default="http://localhost:5173"
)


# --------------------------------------------------
# MIDDLEWARE
# --------------------------------------------------

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "axes.middleware.AxesMiddleware",
]


# --------------------------------------------------
# AUTHENTICATION BACKENDS (AXES)
# --------------------------------------------------

AUTHENTICATION_BACKENDS = [
    "axes.backends.AxesStandaloneBackend",
    "django.contrib.auth.backends.ModelBackend",
]

AXES_FAILURE_LIMIT = config(
    "AXES_FAILURE_LIMIT",
    default=5,
    cast=int
)

AXES_COOLOFF_TIME = config(
    "AXES_COOLOFF_TIME",
    default=1,
    cast=int
)

AXES_RESET_ON_SUCCESS = True
AXES_LOCKOUT_PARAMETERS = ["username", "ip_address"]


# --------------------------------------------------
# URL CONFIGURATION
# --------------------------------------------------

ROOT_URLCONF = "config.urls"


# --------------------------------------------------
# TEMPLATES
# --------------------------------------------------

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]


# --------------------------------------------------
# WSGI AND ASGI
# --------------------------------------------------

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"


# --------------------------------------------------
# DATABASE
# --------------------------------------------------

DATABASE_URL = config("DATABASE_URL", default="")

if DATABASE_URL:
    DATABASES = {
        "default": dj_database_url.parse(
            DATABASE_URL,
            conn_max_age=600,
            ssl_require=not DEBUG,
        )
    }
elif not DEBUG:
    raise ImproperlyConfigured(
        "DATABASE_URL is required in production."
    )
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }


# --------------------------------------------------
# PASSWORD VALIDATION
# --------------------------------------------------

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
        "OPTIONS": {
            "min_length": 12,
        },
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]


# --------------------------------------------------
# INTERNATIONALISATION
# --------------------------------------------------

LANGUAGE_CODE = "en-gb"
TIME_ZONE = "Africa/Lagos"
USE_I18N = True
USE_TZ = True


# --------------------------------------------------
# STATIC FILES AND MEDIA STORAGE
# --------------------------------------------------

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

if USE_CLOUDINARY_STORAGE:
    STORAGES = {
        "default": {
            "BACKEND": (
                "cloudinary_storage.storage.MediaCloudinaryStorage"
            ),
        },
        "staticfiles": {
            "BACKEND": (
                "whitenoise.storage."
                "CompressedManifestStaticFilesStorage"
            ),
        },
    }
    CLOUDINARY_STORAGE = {
        "CLOUD_NAME": CLOUDINARY_CLOUD_NAME,
        "API_KEY": CLOUDINARY_API_KEY,
        "API_SECRET": CLOUDINARY_API_SECRET,
    }
else:
    STORAGES = {
        "default": {
            "BACKEND": (
                "django.core.files.storage.FileSystemStorage"
            ),
        },
        "staticfiles": {
            "BACKEND": (
                "whitenoise.storage."
                "CompressedManifestStaticFilesStorage"
            ),
        },
    }


# --------------------------------------------------
# DEFAULT PRIMARY KEY
# --------------------------------------------------

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


# --------------------------------------------------
# DJANGO REST FRAMEWORK
# --------------------------------------------------

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ],

    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],

    "DEFAULT_THROTTLE_CLASSES": [
        "rest_framework.throttling.AnonRateThrottle",
        "rest_framework.throttling.UserRateThrottle",
    ],

    "DEFAULT_THROTTLE_RATES": {
        "anon": "100/hour",
        "user": "1000/hour",
        "login": "5/hour",
        "registration": "5/hour",
        "checkout": "10/hour",
        "payment": "10/hour",
        "guest_lookup": "5/hour",
        "reviews": "10/hour",
        "consultations": "10/hour",
        "guest_order_lookup": "5/hour",
    },

    "DEFAULT_PAGINATION_CLASS": (
        "rest_framework.pagination.PageNumberPagination"
    ),

    "PAGE_SIZE": 10,
}


# --------------------------------------------------
# JWT CONFIGURATION
# --------------------------------------------------

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=10),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=1),
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": True,
    "UPDATE_LAST_LOGIN": True,
    "AUTH_HEADER_TYPES": ("Bearer",),
}


# --------------------------------------------------
# CORS CONFIGURATION
# --------------------------------------------------

CORS_ALLOWED_ORIGINS = config(
    "CORS_ALLOWED_ORIGINS",
    default="http://localhost:5173,http://127.0.0.1:5173",
    cast=Csv()
)

CORS_ALLOW_CREDENTIALS = True


# --------------------------------------------------
# FILE UPLOAD LIMITS
# --------------------------------------------------

DATA_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024
FILE_UPLOAD_MAX_MEMORY_SIZE = 5 * 1024 * 1024
FILE_UPLOAD_PERMISSIONS = 0o644


# --------------------------------------------------
# PRODUCTION SECURITY SETTINGS
# --------------------------------------------------

if not DEBUG:
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
    X_FRAME_OPTIONS = "DENY"
    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = False
    SECURE_PROXY_SSL_HEADER = (
        "HTTP_X_FORWARDED_PROTO",
        "https",
    )