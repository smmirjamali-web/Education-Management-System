from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.users.models import CustomUser, Teacher


class Command(BaseCommand):
    help = "Create a new user with a specific role."

    def add_arguments(self, parser):
        parser.add_argument("--username", required=True)
        parser.add_argument("--password", required=True)
        parser.add_argument("--role", type=str, choices=CustomUser.Role.values, required=True,help="User role")
        parser.add_argument("--phone")
        parser.add_argument("--emergency-phone")


    def handle(self, *args, **options):
        username = options["username"]
        password = options["password"]
        role = options["role"]

        
        with transaction.atomic():
            user = CustomUser.objects.create_user(username=username, password=password, role=role)

            if role == CustomUser.Role.TEACHER:
                phone = options["phone"]
                emergency_phone = options["emergency_phone"]

                if not phone or not emergency_phone:
                    raise CommandError("Teacher must have phone and emergency phone.")
                                
                Teacher.objects.create(user=user, phone=phone, emergency_phone=emergency_phone)

        self.stdout.write(self.style.SUCCESS(f"User '{username}' created successfuly."))
        