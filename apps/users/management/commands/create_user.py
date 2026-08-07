# apps/users/management/commands/create_user.py
from django.core.management.base import BaseCommand

from apps.users.models import CustomUser, School, Teacher


class Command(BaseCommand):
    help = "Create a new user with teacher role"

    def add_arguments(self, parser):
        parser.add_argument("--username", type=str, required=True)
        parser.add_argument("--password", type=str, required=True)
        parser.add_argument("--role", type=str, required=True)
        parser.add_argument("--phone", type=str, required=True)
        parser.add_argument("--emergency_phone", type=str, required=True)
        parser.add_argument("--school_id", type=int, required=True)

    def handle(self, *args, **options):
        username = options["username"]
        password = options["password"]
        role = options["role"]
        phone = options["phone"]
        emergency_phone = options["emergency_phone"]
        school_id = options["school_id"]

        try:
            school = School.objects.get(id=school_id)
        except School.DoesNotExist:
            self.stdout.write(
                self.style.ERROR(f"School with id {school_id} does not exist")
            )
            return

        if CustomUser.objects.filter(username=username).exists():
            self.stdout.write(self.style.ERROR(f"User {username} already exists!"))
            return

        user = CustomUser.objects.create_user(
            username=username, password=password, role=role
        )

        Teacher.objects.create(
            user=user, phone=phone, emergency_phone=emergency_phone, school=school
        )

        self.stdout.write(self.style.SUCCESS(f"User {username} created successfully"))
