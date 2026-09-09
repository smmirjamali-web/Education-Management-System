from datetime import datetime
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase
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
    TeacherMonthlyPayroll,
)
from apps.users.payroll import calculate_teacher_payroll


class PayrollCalculationTests(TestCase):
    def setUp(self):
        self.user = CustomUser.objects.create_user(
            username="teacher1",
            password="testpass123",
            first_name="Ali",
            last_name="Ahmadi",
            role=CustomUser.Role.TEACHER,
        )

        self.teacher = Teacher.objects.create(
            user=self.user,
            phone="09120000000",
            emergency_phone="09121111111",
        )

        self.school = School.objects.create(
            name="Test School",
            address="Test Address",
        )

        self.term = AcademicTerm.objects.create(
            title="Term 1405",
            term_type=AcademicTerm.TermType.REGULAR,
            start_date=datetime(2026, 1, 1).date(),
            end_date=datetime(2026, 6, 30).date(),
        )

        self.class_90 = Class.objects.create(
            title="Math",
            school=self.school,
            academic_term=self.term,
            session_duration=90,
        )

        TeacherClassAssignment.objects.create(
            teacher=self.teacher,
            assigned_class=self.class_90,
            start_date=datetime(2026, 1, 1).date(),
            end_date=datetime(2026, 6, 30).date(),
        )

        self.rate = TeacherHourlyRate.objects.create(
            teacher=self.teacher,
            academic_term=self.term,
            hourly_rate=Decimal("200000"),
        )

    def create_session_report(
        self,
        session_number,
        held_at,
        status=SessionReport.Status.APPROVED,
        is_late=False,
        assigned_class=None,
    ):
        assigned_class = assigned_class or self.class_90

        session = ClassSession.objects.create(
            assigned_class=assigned_class,
            session_number=session_number,
            held_at=timezone.make_aware(held_at),
        )

        return SessionReport.objects.create(
            session=session,
            topics_covered="Test topic",
            present_students_count=10,
            absent_students_count=0,
            status=status,
            is_late=is_late,
        )

    def test_solved_example(self):
        """
        10 sessions × 90 minutes
        2 sessions × 60 minutes
        1 session × 120 minutes
        1 late report

        x = 200,000

        10 × 200,000 = 2,000,000
        2 × (200,000 × 0.7) = 280,000
        1 × (200,000 × 1.3) = 260,000

        Total = 2,540,000
        """

        for i in range(10):
            self.create_session_report(
                session_number=i + 1,
                held_at=datetime(2026, 3, 1 + i, 10, 0),
            )

        class_60 = Class.objects.create(
            title="English 60",
            school=self.school,
            academic_term=self.term,
            session_duration=60,
        )

        TeacherClassAssignment.objects.create(
            teacher=self.teacher,
            assigned_class=class_60,
            start_date=datetime(2026, 1, 1).date(),
            end_date=datetime(2026, 6, 30).date(),
        )

        for i in range(2):
            self.create_session_report(
                session_number=i + 1,
                held_at=datetime(2026, 3, 20 + i, 10, 0),
                assigned_class=class_60,
            )

        class_120 = Class.objects.create(
            title="English 120",
            school=self.school,
            academic_term=self.term,
            session_duration=120,
        )

        TeacherClassAssignment.objects.create(
            teacher=self.teacher,
            assigned_class=class_120,
            start_date=datetime(2026, 1, 1).date(),
            end_date=datetime(2026, 6, 30).date(),
        )

        self.create_session_report(
            session_number=1,
            held_at=datetime(2026, 3, 25, 10, 0),
            assigned_class=class_120,
        )

        # This report must not affect payroll.
        self.create_session_report(
            session_number=99,
            held_at=datetime(2026, 3, 26, 10, 0),
            is_late=True,
        )

        payroll = calculate_teacher_payroll(
            teacher=self.teacher,
            year=2026,
            month=3,
        )

        self.assertEqual(payroll.count_60, 2)
        self.assertEqual(payroll.count_90, 10)
        self.assertEqual(payroll.count_120, 1)
        self.assertEqual(payroll.gross_amount, Decimal("2540000"))

    def test_no_approved_reports_results_in_zero_payroll(self):
        self.create_session_report(
            session_number=1,
            held_at=datetime(2026, 3, 10, 10, 0),
            status=SessionReport.Status.SUBMITTED,
        )

        payroll = calculate_teacher_payroll(
            teacher=self.teacher,
            year=2026,
            month=3,
        )

        self.assertEqual(payroll.count_60, 0)
        self.assertEqual(payroll.count_90, 0)
        self.assertEqual(payroll.count_120, 0)
        self.assertEqual(payroll.gross_amount, Decimal("0"))

    def test_rejected_report_is_not_included(self):
        self.create_session_report(
            session_number=1,
            held_at=datetime(2026, 3, 10, 10, 0),
            status=SessionReport.Status.REJECTED,
        )

        payroll = calculate_teacher_payroll(
            teacher=self.teacher,
            year=2026,
            month=3,
        )

        self.assertEqual(payroll.gross_amount, Decimal("0"))

    def test_late_report_is_not_included(self):
        self.create_session_report(
            session_number=1,
            held_at=datetime(2026, 3, 10, 10, 0),
            is_late=True,
        )

        payroll = calculate_teacher_payroll(
            teacher=self.teacher,
            year=2026,
            month=3,
        )

        self.assertEqual(payroll.gross_amount, Decimal("0"))

    def test_summer_term_multiplier(self):
        summer_term = AcademicTerm.objects.create(
            title="Summer 1405",
            term_type=AcademicTerm.TermType.SUMMER,
            start_date=datetime(2026, 7, 1).date(),
            end_date=datetime(2026, 9, 30).date(),
        )

        summer_class = Class.objects.create(
            title="Summer Math",
            school=self.school,
            academic_term=summer_term,
            session_duration=90,
        )

        TeacherClassAssignment.objects.create(
            teacher=self.teacher,
            assigned_class=summer_class,
            start_date=datetime(2026, 7, 1).date(),
            end_date=datetime(2026, 9, 30).date(),
        )

        TeacherHourlyRate.objects.create(
            teacher=self.teacher,
            academic_term=summer_term,
            hourly_rate=Decimal("200000"),
        )

        self.create_session_report(
            session_number=1,
            held_at=datetime(2026, 7, 10, 10, 0),
            assigned_class=summer_class,
        )

        payroll = calculate_teacher_payroll(
            teacher=self.teacher,
            year=2026,
            month=7,
        )

        self.assertEqual(payroll.gross_amount, Decimal("220000"))

    def test_missing_hourly_rate_raises_validation_error(self):
        TeacherHourlyRate.objects.filter(
            teacher=self.teacher,
            academic_term=self.term,
        ).delete()

        self.create_session_report(
            session_number=1,
            held_at=datetime(2026, 3, 10, 10, 0),
        )

        with self.assertRaises(ValidationError):
            calculate_teacher_payroll(
                teacher=self.teacher,
                year=2026,
                month=3,
            )

    def test_invalid_month_raises_validation_error(self):
        with self.assertRaises(ValidationError):
            calculate_teacher_payroll(
                teacher=self.teacher,
                year=2026,
                month=13,
            )

    def test_paid_payroll_cannot_be_recalculated(self):
        payroll = TeacherMonthlyPayroll.objects.create(
            teacher=self.teacher,
            year=2026,
            month=3,
            gross_amount=Decimal("200000"),
            is_paid=True,
        )

        self.create_session_report(
            session_number=1,
            held_at=datetime(2026, 3, 10, 10, 0),
        )

        with self.assertRaises(ValidationError):
            calculate_teacher_payroll(
                teacher=self.teacher,
                year=2026,
                month=3,
            )

        payroll.refresh_from_db()

        self.assertEqual(payroll.gross_amount, Decimal("200000"))
        self.assertTrue(payroll.is_paid)