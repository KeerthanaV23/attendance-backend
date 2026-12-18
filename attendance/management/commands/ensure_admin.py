import os
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

class Command(BaseCommand):
    help = "Create/update the admin from ADMIN_USERNAME and ADMIN_PASSWORD env vars"
    def handle(self, *a, **k):
        u, p = os.environ.get("ADMIN_USERNAME"), os.environ.get("ADMIN_PASSWORD")
        if not (u and p):
            return self.stdout.write("ADMIN_USERNAME / ADMIN_PASSWORD not set, skipping")
        user, _ = get_user_model().objects.get_or_create(username=u)
        user.is_staff = user.is_superuser = True
        user.first_name = user.first_name or "Admin"
        user.set_password(p); user.save()
        self.stdout.write(f"Admin '{u}' ready")
