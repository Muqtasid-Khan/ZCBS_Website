from django.core.management.base import BaseCommand

from apps.registrations.models import Registration
from apps.studentlist.builtin_sync import sync_registration


class Command(BaseCommand):
    help = "Adds every fully confirmed built-in registration to the 'Registered students' list (safe to run again)."

    def handle(self, *args, **options):
        counts = {"added": 0, "updated": 0, "removed": 0}
        for reg in Registration.objects.select_related("event").order_by("id"):
            counts[sync_registration(reg)] += 1
        self.stdout.write(f"Done. Added: {counts['added']}, updated: {counts['updated']}, removed/not confirmed: {counts['removed']}")
