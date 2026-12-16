"""Container settings for microcontact, driven by environment variables.

Extends microcontact.settings_common with container-specific database,
static/media paths, secrets and hosts. The container always uses PostgreSQL
(like production) and serves development frontend assets from .tmp/.
"""

import os

from .settings_common import *  # noqa: F401,F403

SECRET_KEY = os.environ.get(
    "DJANGO_SECRET_KEY",
    "django-insecure-container-dev-only",
)
DEBUG = os.environ.get("DJANGO_DEBUG", "1") == "1"

ALLOWED_HOSTS = [
    host for host in os.environ.get("DJANGO_ALLOWED_HOSTS", "").split(",") if host
]

# Used by microcontact.views.proxy_maps (the /proxymaps endpoint).
GMAPIKEY = os.environ.get("GMAPIKEY", "")

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "HOST": os.environ.get("DJANGO_DB_HOST", "db"),
        "PORT": os.environ.get("DJANGO_DB_PORT", "5432"),
        "NAME": os.environ.get("DJANGO_DB_NAME", "microcontact"),
        "USER": os.environ.get("DJANGO_DB_USER", "microcontact"),
        "PASSWORD": os.environ.get("DJANGO_DB_PASSWORD", ""),
    }
}

# The container image builds development assets into .tmp via `grunt compile`.
STATICFILES_DIRS = (
    os.path.join(BASE_DIR, ".tmp"),
)

MEDIA_ROOT = os.environ.get("DJANGO_MEDIA_ROOT", "/app/media")
