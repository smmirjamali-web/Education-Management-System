from datetime import date

from django.core.management.base import BaseCommand

from apps.users.models import (
    AcademicTerm,
    Class,
    CustomUser,
    School,
    Teacher,
    TeacherClassAssignment,
)


class Command(BaseCommand):
    help = "راه‌اندازی دیتابیس با داده‌های نمونه برای امتحان کردن سیستم (فاز ۱)"

    def handle(self, *args, **options):
        self.stdout.write("در حال ایجاد داده‌های نمونه...")

        school, _ = School.objects.get_or_create(
            name="مدرسه نمونه شهید بهشتی",
            defaults={"address": "تهران، خیابان آزادی"},
        )

        term, _ = AcademicTerm.objects.get_or_create(
            title="ترم تابستان ۱۴۰۵",
            defaults={
                "term_type": AcademicTerm.TermType.SUMMER,
                "start_date": date(2026, 7, 1),
                "end_date": date(2026, 9, 30),
            },
        )

        teacher_user, created_t = CustomUser.objects.get_or_create(
            username="teacher_sample",
            defaults={
                "role": CustomUser.Role.TEACHER,
                "first_name": "علی",
                "last_name": "محمدی",
            },
        )
        if created_t:
            teacher_user.set_password("pass1234")
            teacher_user.save()

        teacher_profile, _ = Teacher.objects.get_or_create(
            user=teacher_user,
            defaults={"phone": "09121112233", "emergency_phone": "09129998877"},
        )

        edu_user, created_e = CustomUser.objects.get_or_create(
            username="education_officer",
            defaults={
                "role": CustomUser.Role.EDUCATION_OFFICER,
                "first_name": "مریم",
                "last_name": "احمدی",
            },
        )
        if created_e:
            edu_user.set_password("pass1234")
            edu_user.save()

        fin_user, created_f = CustomUser.objects.get_or_create(
            username="finance_officer",
            defaults={
                "role": CustomUser.Role.FINANCE_OFFICER,
                "first_name": "رضا",
                "last_name": "حسینی",
            },
        )
        if created_f:
            fin_user.set_password("pass1234")
            fin_user.save()

        sample_class, _ = Class.objects.get_or_create(
            title="کلاس پایتون مقدماتی",
            school=school,
            academic_term=term,
            defaults={"session_duration": Class.DurationChoices.MIN_90},
        )

        TeacherClassAssignment.objects.get_or_create(
            teacher=teacher_profile,
            assigned_class=sample_class,
            start_date=date(2026, 7, 1),
        )

        self.stdout.write(
            self.style.SUCCESS(
                "داده‌های نمونه با موفقیت ساخته شدند! (رمز همه کاربران نمونه: pass1234)"
            )
        )
