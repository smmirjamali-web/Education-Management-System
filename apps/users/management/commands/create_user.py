from django.core.management.base import BaseCommand

from apps.users.models import CustomUser, Teacher


class Command(BaseCommand):
    help = "ایجاد کاربر جدید بر اساس نقش (Teacher, Education Officer, Finance Officer)"

    def add_arguments(self, parser):
        parser.add_argument("--username", type=str, required=True, help="نام کاربری")
        parser.add_argument("--password", type=str, required=True, help="رمز عبور")
        parser.add_argument(
            "--role",
            type=str,
            choices=[
                CustomUser.Role.TEACHER,
                CustomUser.Role.EDUCATION_OFFICER,
                CustomUser.Role.FINANCE_OFFICER,
            ],
            required=True,
            help="نقش کاربر",
        )
        parser.add_argument("--phone", type=str, default="", help="شماره تماس مربی")
        parser.add_argument(
            "--emergency_phone", type=str, default="", help="شماره تماس اضطراری مربی"
        )

    def handle(self, *args, **options):
        username = options["username"]
        password = options["password"]
        role = options["role"]

        if CustomUser.objects.filter(username=username).exists():
            self.stdout.write(
                self.style.WARNING(f"User with username '{username}' already exists.")
            )
            return

        user = CustomUser.objects.create_user(
            username=username,
            password=password,
            role=role,
        )

        if role == CustomUser.Role.TEACHER:
            phone = options.get("phone") or "09120000000"
            emergency_phone = options.get("emergency_phone") or "09129999999"
            Teacher.objects.create(
                user=user,
                phone=phone,
                emergency_phone=emergency_phone,
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"Successfully created user '{username}' with role '{role}'."
            )
        )
