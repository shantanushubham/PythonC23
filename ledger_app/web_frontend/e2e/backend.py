"""Start the real Django app against an isolated, temporary browser-test DB."""

import os
import signal
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import django
from django.conf import settings
from django.core.management import call_command


def exit_on_signal(*_):
    raise SystemExit(0)


def main():
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "django_backend"))
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    signal.signal(signal.SIGTERM, exit_on_signal)
    with TemporaryDirectory(prefix="ledger-e2e-") as directory:
        settings.DATABASES = {
            "default": {
                "ENGINE": "django.db.backends.sqlite3",
                "NAME": Path(directory) / "ledger.sqlite3",
            }
        }
        settings.ALLOWED_HOSTS = ["127.0.0.1"]
        django.setup()
        from tasks import celery_app

        celery_app.conf.update(broker_url="memory://", result_backend="cache+memory://")
        call_command("migrate", interactive=False, verbosity=0)
        call_command("runserver", "127.0.0.1:8800", use_reloader=False)


if __name__ == "__main__":
    main()
