"""
Non-interactive superuser creation for Horilla.sh automated provisioning.

Usage:
    python manage.py horilla_create_superuser --email admin@acme.horilla.sh --password SECRET
"""
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

User = get_user_model()


class Command(BaseCommand):
    help = "Non-interactive superuser creation for Horilla.sh provisioning."

    def add_arguments(self, parser):
        parser.add_argument("--email", required=True, help="Admin email (also used as username)")
        parser.add_argument("--password", required=True, help="Admin password")

    def handle(self, *args, **options):
        email = options["email"]
        password = options["password"]

        if User.objects.filter(username=email).exists():
            self.stdout.write(self.style.WARNING(f"User '{email}' already exists — skipping."))
            return

        User.objects.create_superuser(
            username=email,
            email=email,
            password=password,
        )

        self.stdout.write(self.style.SUCCESS(f"Superuser created: {email}"))
