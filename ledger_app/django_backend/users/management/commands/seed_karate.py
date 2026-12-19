from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

User = get_user_model()

STAFF_EMAIL = "staff@example.com"
STAFF_PASSWORD = "Str0ng-Passw0rd!"


class Command(BaseCommand):
    help = "Seed the Karate mock database with a staff user."

    def handle(self, *args, **options):
        user, created = User.objects.get_or_create(
            username=STAFF_EMAIL,
            defaults={"email": STAFF_EMAIL, "is_staff": True},
        )
        user.email = STAFF_EMAIL
        user.is_staff = True
        user.is_active = True
        user.set_password(STAFF_PASSWORD)
        user.save()
        action = "created" if created else "updated"
        self.stdout.write(self.style.SUCCESS(f"Staff user {STAFF_EMAIL} {action}."))
