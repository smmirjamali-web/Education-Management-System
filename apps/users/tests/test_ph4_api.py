from datetime import date, datetime
from decimal import Decimal

from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from apps.reports.models import ClassSession, SessionReport
from apps.users.models import (
    AcademicTerm,
    Class,
    CustomUser,
    School,
    Teacher,
    TeacherClassAssignment,
    TeacherHourlyRate,
    TeacherMonthlyPayroll,
)


class Phase4APITest(APITestCase):
    def setUp(self):
        self.finance_officer = CustomUser.objects.create_user(
            username="fin_user",
            password="password123",
            role=CustomUser.Role.FINANCE_OFFICER,
        )
        self.edu_officer = CustomUser.objects.create_user(
            username="edu_user",
            password="password123",
            role=CustomUser.Role.EDUCATION_OFFICER,
        )
        self.teacher_user = CustomUser.objects.create_user(
            username="teacher_user",
            password="password123",
            role=CustomUser.Role.TEACHER,
        )
        self.teacher = Teacher.objects.create(
            user=self.teacher_user,
            phone="09123334455",
            emergency_phone="09129998877",
        )
        self.school = School.objects.create(
            name="مدرسه تست",
            address="تهران",
        )
        self.term = AcademicTerm.objects.create(
            title="ترم ۱۴۰۵",
            term_type=AcademicTerm.TermType.REGULAR,
            start_date=date(2026, 1, 1),
            end_date=date(2026, 6, 30),
        )
        self.class_90 = Class.objects.create(
            title="کلاس ریاضی",
            school=self.school,
            academic_term=self.term,
            session_duration=90,
        )
        TeacherClassAssignment.objects.create(
            teacher=self.teacher,
            assigned_class=self.class_90,
            start_date=date(2026, 1, 1),
            end_date=date(2026, 6, 30),
        )

    # --- تست‌های نرخ حقوق ---

    def test_finance_officer_can_set_hourly_rate(self):
        self.client.force_authenticate(user=self.finance_officer)
        response = self.client.post(
            "/api/users/hourly-rates/",
            {
                "teacher": self.teacher.id,
                "academic_term": self.term.id,
                "hourly_rate": "250000",
            },
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(TeacherHourlyRate.objects.count(), 1)

    def test_teacher_cannot_set_hourly_rate(self):
        self.client.force_authenticate(user=self.teacher_user)
        response = self.client.post(
            "/api/users/hourly-rates/",
            {
                "teacher": self.teacher.id,
                "academic_term": self.term.id,
                "hourly_rate": "250000",
            },
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_education_officer_cannot_set_hourly_rate(self):
        self.client.force_authenticate(user=self.edu_officer)
        response = self.client.post(
            "/api/users/hourly-rates/",
            {
                "teacher": self.teacher.id,
                "academic_term": self.term.id,
                "hourly_rate": "250000",
            },
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    # --- تست‌های محاسبه حقوق ---

    def test_finance_officer_can_calculate_payroll(self):
        TeacherHourlyRate.objects.create(
            teacher=self.teacher,
            academic_term=self.term,
            hourly_rate=Decimal("200000"),
        )
        session = ClassSession.objects.create(
            assigned_class=self.class_90,
            session_number=1,
            held_at=timezone.make_aware(datetime(2026, 3, 10, 10, 0)),
        )
        SessionReport.objects.create(
            session=session,
            topics_covered="فصل اول",
            present_students_count=10,
            absent_students_count=0,
            status=SessionReport.Status.APPROVED,
            is_late=False,
        )
        self.client.force_authenticate(user=self.finance_officer)
        response = self.client.post(
            "/api/users/payrolls/calculate/",
            {"teacher": self.teacher.id, "year": 2026, "month": 3},
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(Decimal(response.data["gross_amount"]), Decimal("200000"))

    def test_teacher_cannot_calculate_payroll(self):
        self.client.force_authenticate(user=self.teacher_user)
        response = self.client.post(
            "/api/users/payrolls/calculate/",
            {"teacher": self.teacher.id, "year": 2026, "month": 3},
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_finance_officer_can_calculate_all_payrolls(self):
        TeacherHourlyRate.objects.create(
            teacher=self.teacher,
            academic_term=self.term,
            hourly_rate=Decimal("200000"),
        )
        self.client.force_authenticate(user=self.finance_officer)
        response = self.client.post(
            "/api/users/payrolls/calculate-all/",
            {"year": 2026, "month": 3},
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsInstance(response.data, list)

    def test_teacher_can_see_only_own_payroll(self):
        TeacherMonthlyPayroll.objects.create(
            teacher=self.teacher,
            year=2026,
            month=3,
            gross_amount=Decimal("500000"),
        )
        other_user = CustomUser.objects.create_user(
            username="other_teacher",
            password="pass",
            role=CustomUser.Role.TEACHER,
        )
        other_teacher = Teacher.objects.create(
            user=other_user, phone="09100000000"
        )
        TeacherMonthlyPayroll.objects.create(
            teacher=other_teacher,
            year=2026,
            month=3,
            gross_amount=Decimal("700000"),
        )
        self.client.force_authenticate(user=self.teacher_user)
        response = self.client.get("/api/users/payrolls/my/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(
            Decimal(response.data[0]["gross_amount"]), Decimal("500000")
        )

    def test_finance_officer_can_list_all_payrolls(self):
        TeacherMonthlyPayroll.objects.create(
            teacher=self.teacher,
            year=2026,
            month=3,
            gross_amount=Decimal("500000"),
        )
        self.client.force_authenticate(user=self.finance_officer)
        response = self.client.get("/api/users/payrolls/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    # --- تست end-to-end کامل ---

    def test_full_end_to_end_flow(self):
        """
        تست کامل مسیر سیستم از ابتدا تا انتها:
        ساخت نرخ → ثبت گزارش‌های تأییدشده → محاسبه حقوق
        """
        TeacherHourlyRate.objects.create(
            teacher=self.teacher,
            academic_term=self.term,
            hourly_rate=Decimal("200000"),
        )

        class_60 = Class.objects.create(
            title="کلاس زبان",
            school=self.school,
            academic_term=self.term,
            session_duration=60,
        )
        TeacherClassAssignment.objects.create(
            teacher=self.teacher,
            assigned_class=class_60,
            start_date=date(2026, 1, 1),
            end_date=date(2026, 6, 30),
        )

        class_120 = Class.objects.create(
            title="کلاس فیزیک",
            school=self.school,
            academic_term=self.term,
            session_duration=120,
        )
        TeacherClassAssignment.objects.create(
            teacher=self.teacher,
            assigned_class=class_120,
            start_date=date(2026, 1, 1),
            end_date=date(2026, 6, 30),
        )

        # ۱۰ جلسه ۹۰ دقیقه‌ای تأییدشده
        for i in range(10):
            s = ClassSession.objects.create(
                assigned_class=self.class_90,
                session_number=i + 1,
                held_at=timezone.make_aware(datetime(2026, 3, i + 1, 10, 0)),
            )
            SessionReport.objects.create(
                session=s,
                topics_covered="موضوع",
                present_students_count=10,
                absent_students_count=0,
                status=SessionReport.Status.APPROVED,
                is_late=False,
            )

        # ۲ جلسه ۶۰ دقیقه‌ای تأییدشده
        for i in range(2):
            s = ClassSession.objects.create(
                assigned_class=class_60,
                session_number=i + 1,
                held_at=timezone.make_aware(datetime(2026, 3, 20 + i, 10, 0)),
            )
            SessionReport.objects.create(
                session=s,
                topics_covered="موضوع",
                present_students_count=10,
                absent_students_count=0,
                status=SessionReport.Status.APPROVED,
            )