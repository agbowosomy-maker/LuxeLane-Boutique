
import os
from pathlib import Path

import dj_database_url
from decouple import Config, RepositoryEnv


BASE_DIR = Path(__file__).resolve().parent.parent
TEST_ENV_FILE = BASE_DIR / ".env.test"

if not TEST_ENV_FILE.exists():
    raise FileNotFoundError(
        f"Test environment file not found: {TEST_ENV_FILE}"
    )

test_env = Config(RepositoryEnv(str(TEST_ENV_FILE)))

# Force test-only settings before importing the main settings module.
# This prevents production credentials from being picked up.
os.environ["DJANGO_SECRET_KEY"] = test_env(
    "DJANGO_SECRET_KEY"
)
os.environ["DEBUG"] = test_env(
    "DEBUG",
    default="True",
)
os.environ["ALLOWED_HOSTS"] = test_env(
    "ALLOWED_HOSTS",
    default="localhost,127.0.0.1,testserver",
)

os.environ["PAYSTACK_SECRET_KEY"] = test_env(
    "PAYSTACK_SECRET_KEY",
    default="sk_test_placeholder",
)
os.environ["PAYSTACK_PUBLIC_KEY"] = test_env(
    "PAYSTACK_PUBLIC_KEY",
    default="pk_test_placeholder",
)
os.environ["PAYSTACK_WEBHOOK_SECRET"] = test_env(
    "PAYSTACK_WEBHOOK_SECRET",
    default="test-webhook-secret-placeholder",
)
os.environ["PAYSTACK_BASE_URL"] = test_env(
    "PAYSTACK_BASE_URL",
    default="https://api.paystack.co",
)

os.environ["FRONTEND_URL"] = test_env(
    "FRONTEND_URL",
    default="http://127.0.0.1:5173",
)

os.environ["EMAIL_BACKEND"] = (
    "django.core.mail.backends.locmem.EmailBackend"
)
os.environ["EMAIL_HOST_PASSWORD"] = ""

# TEST_DATABASE_URL, when supplied, takes priority.
TEST_DATABASE_URL = os.environ.get(
    "TEST_DATABASE_URL",
    test_env("DATABASE_URL", default="sqlite:///test_db.sqlite3"),
)

os.environ["DATABASE_URL"] = TEST_DATABASE_URL

from .settings import *


# Explicit test configuration
SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]
DEBUG = True

ALLOWED_HOSTS = [
    "localhost",
    "127.0.0.1",
    "testserver",
]

# Use PostgreSQL when TEST_DATABASE_URL points to PostgreSQL.
# Otherwise use a separate SQLite test database.
if TEST_DATABASE_URL.startswith(
    ("postgres://", "postgresql://")
):
    DATABASES = {
        "default": dj_database_url.parse(
            TEST_DATABASE_URL,
            conn_max_age=0,
        )
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "test_db.sqlite3",
        }
    }

# Django will locate fixtures in this folder.
FIXTURE_DIRS = [
    BASE_DIR / "apps" / "catalog" / "tests" / "fixtures",
]

# Prevent real email delivery during tests.
EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"

# Faster password hashing in the test environment.
PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.MD5PasswordHasher",
]

# Isolate uploaded test files.
MEDIA_ROOT = BASE_DIR / "test_media"

# Keep tests independent of any external cache.
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
    }
}
