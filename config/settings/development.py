from .base import *

DEBUG = True

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Eager execution for celery to avoid needing redis running locally
CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_STORE_EAGER_RESULT = True

# Email dummy backend for development
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
