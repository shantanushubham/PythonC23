"""
Settings for Karate API tests.

Uses a local SQLite file as a mock database so the suite never touches the
real Postgres ledger. Start the app with:

    DJANGO_SETTINGS_MODULE=config.settings_karate python manage.py migrate
    DJANGO_SETTINGS_MODULE=config.settings_karate python manage.py seed_karate
    DJANGO_SETTINGS_MODULE=config.settings_karate python manage.py runserver 127.0.0.1:8001
"""

from .settings import *  # noqa: F403

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "karate" / "mock_db.sqlite3",  # noqa: F405
    }
}
