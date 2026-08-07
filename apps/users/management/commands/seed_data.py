# apps/users/management/commands/seed_data.py
from django.core.management.base import BaseCommand

from apps.users.models import CustomUser, School, Teacher


class Command(BaseCommand):
    help = "Seed initial data for development"

    def handle(self, *args, **options):
        school, _ = School.objects.get_or_create(
            name="Sample School",
        )

        teacher_user, created = CustomUser.objects.get_or_create(
            username="teacher",
            defaults={"role": CustomUser.Role.TEACHER},
        )

        if created:
            self.stdout.write(self.style.SUCCESS("Teacher user created"))
        else:
            self.stdout.write(self.style.WARNING("Teacher user already exists"))

        teacher, created = Teacher.objects.get_or_create(
            user=teacher_user,
            defaults={
                "phone": "09183677009",
                "emergency_phone": "09183677009",
                "school": school,
            },
        )

        if created:
            self.stdout.write(self.style.SUCCESS("Teacher profile created"))
        else:
            self.stdout.write(self.style.WARNING("Teacher profile already exists"))

        self.stdout.write(self.style.SUCCESS("Data seeded successfully!"))
