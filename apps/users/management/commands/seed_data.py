from datetime import date

from django.core.management.base import BaseCommand
from django.db import transaction

from apps.users.models import (
    AcademicTerm,
    Class,
    CustomUser,
    School,
    Teacher,
    TeacherClassAssignment,
)


class Command(BaseCommand):
    help = "Seeds initial demo data for Phase 1 & Phase 2 testing."

    @transaction.atomic
    def handle(self, *args, **kwargs):
        self.stdout.write("Seeding data for Phase 2...")

        # 1. کاربران و مربی‌ها (Users & Teachers)
        # مربی اول
        u_teacher1, _ = CustomUser.objects.get_or_create(
            username="teacher_sample",
            defaults={
                "first_name": "علی",
                "last_name": "محمدی",
                "role": CustomUser.Role.TEACHER,
            },
        )
        u_teacher1.set_password("pass1234")
        u_teacher1.save()

        t_profile1, _ = Teacher.objects.get_or_create(
            user=u_teacher1,
            defaults={"phone": "09121111111", "emergency_phone": "09129991111"},
        )

        # مربی دوم
        u_teacher2, _ = CustomUser.objects.get_or_create(
            username="teacher_reza",
            defaults={
                "first_name": "رضا",
                "last_name": "حسینی",
                "role": CustomUser.Role.TEACHER,
            },
        )
        u_teacher2.set_password("pass1234")
        u_teacher2.save()

        t_profile2, _ = Teacher.objects.get_or_create(
            user=u_teacher2,
            defaults={"phone": "09122222222", "emergency_phone": "09129992222"},
        )

        # مسئول آموزش (Education Officer)
        u_edu, _ = CustomUser.objects.get_or_create(
            username="education_officer",
            defaults={
                "first_name": "مریم",
                "last_name": "احمدی",
                "role": CustomUser.Role.EDUCATION_OFFICER,
            },
        )
        u_edu.set_password("pass1234")
        u_edu.save()

        # مسئول مالی (Finance Officer)
        u_fin, _ = CustomUser.objects.get_or_create(
            username="finance_officer",
            defaults={
                "first_name": "حسین",
                "last_name": "رضایی",
                "role": CustomUser.Role.FINANCE_OFFICER,
            },
        )
        u_fin.set_password("pass1234")
        u_fin.save()

        # 2. مدرسه‌ها (Schools)
        school1, _ = School.objects.get_or_create(
            name="مدرسه نمونه شهید بهشتی",
            defaults={"address": "تهران، خیابان آزادی، پلاک ۱۰"},
        )
        school2, _ = School.objects.get_or_create(
            name="دبیرستان علامه حلی",
            defaults={"address": "تهران، خیابان ولیعصر، بالاتر از ونک"},
        )

        # 3. ترم‌های تحصیلی (Academic Terms)
        term_summer, _ = AcademicTerm.objects.get_or_create(
            title="ترم تابستان ۱۴۰۵",
            defaults={
                "term_type": AcademicTerm.TermType.SUMMER,
                "start_date": date(2026, 6, 22),
                "end_date": date(2026, 9, 22),
            },
        )
        term_fall, _ = AcademicTerm.objects.get_or_create(
            title="ترم پاییز ۱۴۰۵",
            defaults={
                "term_type": AcademicTerm.TermType.REGULAR,
                "start_date": date(2026, 9, 23),
                "end_date": date(2026, 12, 22),
            },
        )

        # 4. کلاس‌ها (Classes)
        class_python, _ = Class.objects.get_or_create(
            title="پایتون مقدماتی",
            school=school1,
            academic_term=term_summer,
            defaults={"session_duration": Class.DurationChoices.MIN_90},
        )

        class_django, _ = Class.objects.get_or_create(
            title="جنگو پیشرفته",
            school=school1,
            academic_term=term_summer,
            defaults={"session_duration": Class.DurationChoices.MIN_120},
        )

        class_web, _ = Class.objects.get_or_create(
            title="مبانی وب",
            school=school2,
            academic_term=term_fall,
            defaults={"session_duration": Class.DurationChoices.MIN_60},
        )

        # 5. انتساب مربیان به کلاس‌ها (Teacher Class Assignments)
        # سناریوی ۱: انتساب علی محمدی به کلاس پایتون (تیر ماه)
        TeacherClassAssignment.objects.get_or_create(
            teacher=t_profile1,
            assigned_class=class_python,
            defaults={
                "start_date": date(2026, 6, 22),
                "end_date": date(2026, 7, 22),
            },
        )

        # سناریوی ۲: انتساب رضا حسینی به همان کلاس پایتون بعد از علی محمدی (مرداد تا شهریور - بدون هم‌پوشانی)
        TeacherClassAssignment.objects.get_or_create(
            teacher=t_profile2,
            assigned_class=class_python,
            defaults={
                "start_date": date(2026, 7, 23),
                "end_date": date(2026, 9, 22),
            },
        )

        # سناریوی ۳: انتساب علی محمدی به کلاس جنگو
        TeacherClassAssignment.objects.get_or_create(
            teacher=t_profile1,
            assigned_class=class_django,
            defaults={
                "start_date": date(2026, 6, 22),
                "end_date": date(2026, 9, 22),
            },
        )

        self.stdout.write(
            self.style.SUCCESS("Successfully seeded demo data for Phase 2!")
        )
