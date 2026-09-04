from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient

from apps.reports.models import ClassSession, SessionReport
from apps.users.models import (
    AcademicTerm,
    Class,
    CustomUser,
    School,
    Teacher,
    TeacherClassAssignment,
)


class TestReportApprovalWorkflow(TestCase):
    def setUp(self):
        self.client = APIClient()

        self.teacher_user = CustomUser.objects.create_user(
            username="teacher_test",
            password="Password123!",
            role=CustomUser.Role.TEACHER,
            is_active=True,
        )

        self.teacher = Teacher.objects.create(
            user=self.teacher_user,
            phone="09123456789",
            emergency_phone="09123456789",
        )

        self.officer = CustomUser.objects.create_user(
            username="officer_test",
            password="Password123!",
            role=CustomUser.Role.EDUCATION_OFFICER,
            is_active=True,
        )

        self.other_teacher_user = CustomUser.objects.create_user(
            username="other_teacher",
            password="Password123!",
            role=CustomUser.Role.TEACHER,
            is_active=True,
        )

        self.other_teacher = Teacher.objects.create(
            user=self.other_teacher_user,
            phone="09111111111",
            emergency_phone="09111111111",
        )

        self.school = School.objects.create(
            name="مدرسه تست",
            address="آدرس تست",
        )

        self.term = AcademicTerm.objects.create(
            title="ترم پاییز",
            start_date="2026-01-01",
            end_date="2026-12-31",
        )

        self.class_obj = Class.objects.create(
            title="کلاس تست",
            school=self.school,
            academic_term=self.term,
            session_duration=90,
        )

        TeacherClassAssignment.objects.create(
            teacher=self.teacher,
            assigned_class=self.class_obj,
            start_date="2026-01-01",
        )

        self.session = ClassSession.objects.create(
            assigned_class=self.class_obj,
            session_number=1,
            held_at=timezone.now() - timedelta(hours=2),
        )

        self.create_url = reverse("report-list")

    def authenticate_teacher(self):
        self.client.force_authenticate(user=self.teacher_user)

    def authenticate_officer(self):
        self.client.force_authenticate(user=self.officer)

    def create_and_submit_report(self):
        self.authenticate_teacher()

        create_response = self.client.post(
            self.create_url,
            {
                "session": self.session.id,
                "topics_covered": "فصل اول",
                "homework_assigned": "تمرین اول",
                "absent_students_count": 2,
            },
            format="json",
        )

        self.assertEqual(
            create_response.status_code,
            status.HTTP_201_CREATED,
        )

        report_id = create_response.data["id"]

        submit_response = self.client.post(
            reverse("report-submit", kwargs={"pk": report_id}),
        )

        self.assertEqual(
            submit_response.status_code,
            status.HTTP_200_OK,
        )

        return report_id

    def test_education_officer_can_approve_submitted_report(self):
        report_id = self.create_and_submit_report()

        self.authenticate_officer()

        response = self.client.post(
            reverse("report-approve", kwargs={"pk": report_id}),
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        report = SessionReport.objects.get(pk=report_id)

        self.assertEqual(
            report.status,
            SessionReport.Status.APPROVED,
        )

        self.assertEqual(
            report.reviewed_by,
            self.officer,
        )

        self.assertIsNotNone(report.reviewed_at)

    def test_education_officer_can_reject_submitted_report(self):
        report_id = self.create_and_submit_report()

        self.authenticate_officer()

        response = self.client.post(
            reverse("report-reject", kwargs={"pk": report_id}),
            {
                "rejection_reason": "محتوای گزارش کامل نیست.",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        report = SessionReport.objects.get(pk=report_id)

        self.assertEqual(
            report.status,
            SessionReport.Status.REJECTED,
        )

        self.assertEqual(
            report.rejection_reason,
            "محتوای گزارش کامل نیست.",
        )

        self.assertEqual(
            report.reviewed_by,
            self.officer,
        )

        self.assertIsNotNone(report.reviewed_at)

    def test_education_officer_must_provide_rejection_reason(self):
        report_id = self.create_and_submit_report()

        self.authenticate_officer()

        response = self.client.post(
            reverse("report-reject", kwargs={"pk": report_id}),
            {},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        report = SessionReport.objects.get(pk=report_id)

        self.assertEqual(
            report.status,
            SessionReport.Status.SUBMITTED,
        )

    def test_teacher_can_resubmit_rejected_report(self):
        report_id = self.create_and_submit_report()

        self.authenticate_officer()

        reject_response = self.client.post(
            reverse("report-reject", kwargs={"pk": report_id}),
            {
                "rejection_reason": "لطفاً سرفصل‌ها را اصلاح کنید.",
            },
            format="json",
        )

        self.assertEqual(
            reject_response.status_code,
            status.HTTP_200_OK,
        )

        self.authenticate_teacher()

        response = self.client.post(
            reverse("report-submit", kwargs={"pk": report_id}),
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        report = SessionReport.objects.get(pk=report_id)

        self.assertEqual(
            report.status,
            SessionReport.Status.SUBMITTED,
        )

        self.assertIsNone(
            report.rejection_reason,
        )

    def test_education_officer_cannot_change_report_content(self):
        report_id = self.create_and_submit_report()

        self.authenticate_officer()

        response = self.client.patch(
            reverse("report-detail", kwargs={"pk": report_id}),
            {
                "topics_covered": "تغییر توسط مسئول آموزش",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

        report = SessionReport.objects.get(pk=report_id)

        self.assertEqual(
            report.topics_covered,
            "فصل اول",
        )

    def test_education_officer_cannot_change_approved_report_content(self):
        report_id = self.create_and_submit_report()

        self.authenticate_officer()

        approve_response = self.client.post(
            reverse("report-approve", kwargs={"pk": report_id}),
        )

        self.assertEqual(
            approve_response.status_code,
            status.HTTP_200_OK,
        )

        response = self.client.patch(
            reverse("report-detail", kwargs={"pk": report_id}),
            {
                "topics_covered": "تغییر غیرمجاز",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_teacher_cannot_approve_or_reject_report(self):
        report_id = self.create_and_submit_report()

        self.authenticate_teacher()

        approve_response = self.client.post(
            reverse("report-approve", kwargs={"pk": report_id}),
        )

        self.assertEqual(
            approve_response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

        reject_response = self.client.post(
            reverse("report-reject", kwargs={"pk": report_id}),
            {
                "rejection_reason": "رد توسط مربی",
            },
            format="json",
        )

        self.assertEqual(
            reject_response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_draft_report_cannot_be_approved(self):
        self.authenticate_teacher()

        response = self.client.post(
            self.create_url,
            {
                "session": self.session.id,
                "topics_covered": "فصل اول",
                "homework_assigned": "تمرین",
                "absent_students_count": 0,
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        report_id = response.data["id"]

        self.authenticate_officer()

        response = self.client.post(
            reverse("report-approve", kwargs={"pk": report_id}),
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_draft_report_cannot_be_rejected(self):
        self.authenticate_teacher()

        response = self.client.post(
            self.create_url,
            {
                "session": self.session.id,
                "topics_covered": "فصل اول",
                "homework_assigned": "تمرین",
                "absent_students_count": 0,
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        report_id = response.data["id"]

        self.authenticate_officer()

        response = self.client.post(
            reverse("report-reject", kwargs={"pk": report_id}),
            {
                "rejection_reason": "دلیل رد",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_approved_report_cannot_be_rejected(self):
        report_id = self.create_and_submit_report()

        self.authenticate_officer()

        approve_response = self.client.post(
            reverse("report-approve", kwargs={"pk": report_id}),
        )

        self.assertEqual(
            approve_response.status_code,
            status.HTTP_200_OK,
        )

        response = self.client.post(
            reverse("report-reject", kwargs={"pk": report_id}),
            {
                "rejection_reason": "رد بعد از تایید",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_rejected_report_cannot_be_approved_without_resubmission(self):
        report_id = self.create_and_submit_report()

        self.authenticate_officer()

        reject_response = self.client.post(
            reverse("report-reject", kwargs={"pk": report_id}),
            {
                "rejection_reason": "نیاز به اصلاح",
            },
            format="json",
        )

        self.assertEqual(
            reject_response.status_code,
            status.HTTP_200_OK,
        )

        response = self.client.post(
            reverse("report-approve", kwargs={"pk": report_id}),
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )