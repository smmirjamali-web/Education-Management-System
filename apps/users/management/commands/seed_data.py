from datetime import date, datetime

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.reports.models import ClassSession, SessionReport
from apps.users.models import (
    AcademicTerm,
    Class,
    CustomUser,
    School,
    Teacher,
    TeacherClassAssignment,
    TeacherHourlyRate,
)


class Command(BaseCommand):
    help = "Seeds demo data for Phase 1-4 testing."

    @transaction.atomic
    def handle(self, *args, **kwargs):
        self.stdout.write("Seeding data for Phase 4...")

        # Users / teachers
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

        for username, first_name, last_name, role in [
            ("education_officer", "مریم", "احمدی", CustomUser.Role.EDUCATION_OFFICER),
            ("finance_officer", "حسین", "رضایی", CustomUser.Role.FINANCE_OFFICER),
        ]:
            user, _ = CustomUser.objects.get_or_create(
                username=username,
                defaults={"first_name": first_name, "last_name": last_name, "role": role},
            )
            user.set_password("pass1234")
            user.save()

        # Schools
        school1, _ = School.objects.get_or_create(
            name="مدرسه نمونه شهید بهشتی",
            defaults={"address": "تهران، خیابان آزادی، پلاک ۱۰", "postal_code": "1234567890"},
        )
        school2, _ = School.objects.get_or_create(
            name="دبیرستان علامه حلی",
            defaults={"address": "تهران، خیابان ولیعصر، بالاتر از ونک", "postal_code": "0987654321"},
        )

        # Terms
        term_summer, _ = AcademicTerm.objects.get_or_create(
            title="ترم تابستان ۱۴۰۵",
            defaults={"term_type": AcademicTerm.TermType.SUMMER, "start_date": date(2026, 6, 22), "end_date": date(2026, 9, 22)},
        )
        term_fall, _ = AcademicTerm.objects.get_or_create(
            title="ترم پاییز ۱۴۰۵",
            defaults={"term_type": AcademicTerm.TermType.REGULAR, "start_date": date(2026, 9, 23), "end_date": date(2026, 12, 22)},
        )
        term_payroll, _ = AcademicTerm.objects.get_or_create(
            title="ترم بهار ۱۴۰۵ - تست حقوق",
            defaults={"term_type": AcademicTerm.TermType.REGULAR, "start_date": date(2026, 3, 1), "end_date": date(2026, 6, 21)},
        )

        # Classes
        class_python, _ = Class.objects.get_or_create(
            title="پایتون مقدماتی", school=school1, academic_term=term_summer,
            defaults={"session_duration": Class.DurationChoices.MIN_90},
        )
        class_django, _ = Class.objects.get_or_create(
            title="جنگو پیشرفته", school=school1, academic_term=term_summer,
            defaults={"session_duration": Class.DurationChoices.MIN_120},
        )
        class_web, _ = Class.objects.get_or_create(
            title="مبانی وب", school=school2, academic_term=term_fall,
            defaults={"session_duration": Class.DurationChoices.MIN_60},
        )
        class_payroll, _ = Class.objects.get_or_create(
            title="کلاس تست حقوق", school=school1, academic_term=term_payroll,
            defaults={"session_duration": Class.DurationChoices.MIN_90},
        )

        # Assignments
        assignments = [
            (t_profile1, class_python, date(2026, 6, 22), date(2026, 7, 22)),
            (t_profile2, class_python, date(2026, 7, 23), date(2026, 9, 22)),
            (t_profile1, class_django, date(2026, 6, 22), date(2026, 9, 22)),
            (t_profile2, class_web, date(2026, 9, 23), date(2026, 12, 22)),
            (t_profile1, class_payroll, date(2026, 3, 1), date(2026, 6, 21)),
        ]
        for teacher, assigned_class, start_date, end_date in assignments:
            TeacherClassAssignment.objects.get_or_create(
                teacher=teacher,
                assigned_class=assigned_class,
                defaults={"start_date": start_date, "end_date": end_date},
            )

        # Phase 4 hourly rates. The value is the 90-minute base rate.
        for teacher, term, rate in [
            (t_profile1, term_summer, 100000),
            (t_profile2, term_summer, 100000),
            (t_profile1, term_fall, 120000),
            (t_profile2, term_fall, 120000),
            (t_profile1, term_payroll, 100000),
        ]:
            TeacherHourlyRate.objects.get_or_create(
                teacher=teacher, academic_term=term, defaults={"hourly_rate": rate}
            )

        # Phase 4 payroll demo: 10 approved 90-minute sessions + 1 late report.
        for session_number in range(1, 11):
            session, _ = ClassSession.objects.get_or_create(
                assigned_class=class_payroll,
                session_number=session_number,
                defaults={"held_at": timezone.make_aware(datetime(2026, 3, session_number, 10, 0))},
            )
            SessionReport.objects.update_or_create(
                session=session,
                defaults={
                    "topics_covered": f"سرفصل جلسه {session_number}",
                    "homework_assigned": "تمرین",
                    "present_students_count": 10,
                    "absent_students_count": 0,
                    "status": SessionReport.Status.APPROVED,
                    "is_late": False,
                    "submitted_at": timezone.make_aware(datetime(2026, 3, session_number, 12, 0)),
                },
            )

        late_session, _ = ClassSession.objects.get_or_create(
            assigned_class=class_payroll,
            session_number=11,
            defaults={"held_at": timezone.make_aware(datetime(2026, 3, 26, 10, 0))},
        )
        SessionReport.objects.update_or_create(
            session=late_session,
            defaults={
                "topics_covered": "گزارش ثبت شده با تاخیر",
                "homework_assigned": "تمرین",
                "present_students_count": 10,
                "absent_students_count": 0,
                "status": SessionReport.Status.APPROVED,
                "is_late": True,
                "submitted_at": timezone.make_aware(datetime(2026, 3, 29, 12, 0)),
            },
        )

        self.stdout.write(self.style.SUCCESS("Successfully seeded demo data for Phase 4!"))
        self.stdout.write("Users: teacher_sample, teacher_reza, education_officer, finance_officer")
        self.stdout.write("Password: pass1234")
        self.stdout.write("Payroll demo: teacher_sample / March 2026 / 10 approved 90-min + 1 late")