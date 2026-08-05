from datetime import date

from django.core.management.base import BaseCommand
from django.db import transaction

from apps.users.models import AcademicTerm, Class, CustomUser, School, Teacher


class Command(BaseCommand):
    help = "Seed initial data for development"

    def handle(self, *args, **options):
        with transaction.atomic():
            education_user, created = CustomUser.objects.get_or_create(
                username="education1",
                defaults={
                    "role": CustomUser.Role.EDUCATION_OFFICER,
                },
            )
            if created:
                education_user.set_password("123456")
                education_user.save()

            finance_user, created = CustomUser.objects.get_or_create(
                username="finance1",
                defaults={
                    "role": CustomUser.Role.FINANCE_OFFICER,
                },
            )
            if created:
                finance_user.set_password("654321")
                finance_user.save()

            teacher_user, created = CustomUser.objects.get_or_create(
                username="teacher1",
                defaults={
                    "role": CustomUser.Role.TEACHER,
                },
            )
            if created:
                teacher_user.set_password("987654")
                teacher_user.save()

            teacher, _ = Teacher.objects.get_or_create(
                user=teacher_user,
                defaults={
                    "phone": "09183677009",
                    "emergency_phone": "09183677009",
                },
            )

            school, _ = School.objects.get_or_create(
                name="Sample School",
            )

            term, _ = AcademicTerm.objects.get_or_create(
                title="Summer 2026",
                defaults={
                    "start_date": date(2026, 7, 1),
                    "end_date": date(2026, 9, 30),
                },
            )

            Class.objects.get_or_create(
                title="Python Basics",
                defaults={
                    "school": school,
                    "academic_term": term,
                    "teacher": teacher,
                },
            )

        self.stdout.write(self.style.SUCCESS("Seed data created successfully."))
