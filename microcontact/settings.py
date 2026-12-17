"""
Local development Django settings for microcontact project.

Extends microcontact.settings_common with local defaults (SQLite, DEBUG=True,
a development SECRET_KEY, .tmp static assets, and console logging).
"""

import os

from .settings_common import *  # noqa: F401,F403


# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/

# SECURITY WARNING: keep the secret key used in production secret!
# This setting is a development value; configure a secret value for production.
SECRET_KEY = '7^))vch8#779noksn&k=(c+g(lv3@_paw@oj&pf4+9o#u=iddr'

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True


# Database
# https://docs.djangoproject.com/en/5.2/ref/settings/#databases

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': os.path.join(BASE_DIR, 'db.sqlite3'),
    }
}


# Static files compiled for local development by `grunt compile`
# https://docs.djangoproject.com/en/5.2/howto/static-files/

STATICFILES_DIRS = (
    os.path.join(BASE_DIR, '.tmp'),
)


# Logging, for debugging convenience
# https://docs.djangoproject.com/en/5.2/topics/logging/

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'level': 'DEBUG',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['console'],
            'level': 'INFO',
        },
        'rest_framework': {
            'handlers': ['console'],
            'level': 'INFO',
        },
        'microcontact': {
            'handlers': ['console'],
            'level': 'DEBUG',
        },
        'recordings': {
            'handlers': ['console'],
            'level': 'DEBUG',
        },
    },
}
