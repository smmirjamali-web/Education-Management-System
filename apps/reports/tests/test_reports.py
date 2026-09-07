from datetime import timedelta
from unittest.mock import patch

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


class TestSessionReportWorkflow(TestCase):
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

        self.officer = CustomUser.objects.create_user(
            username="education_officer",
            password="Password123!",
            role=CustomUser.Role.EDUCATION_OFFICER,
            is_active=True,
        )

        self.school = School.objects.create(
            name="مدرسه تست",
            address="آدرس تست",
        )

        self.term = AcademicTerm.objects.create(
            title="ترم پاییز",
            term_type=AcademicTerm.TermType.REGULAR,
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
            end_date=None,
        )

        self.other_class = Class.objects.create(
            title="کلاس مربی دیگر",
            school=self.school,
            academic_term=self.term,
            session_duration=90,
        )

        TeacherClassAssignment.objects.create(
            teacher=self.other_teacher,
            assigned_class=self.other_class,
            start_date="2026-01-01",
            end_date=None,
        )

        self.session = ClassSession.objects.create(
            assigned_class=self.class_obj,
            session_number=1,
            held_at=timezone.now() - timedelta(hours=2),
        )

        self.other_session = ClassSession.objects.create(
            assigned_class=self.other_class,
            session_number=1,
            held_at=timezone.now() - timedelta(hours=2),
        )

        self.report_url = reverse("report-list")

    def authenticate_teacher(self):
        self.client.force_authenticate(user=self.teacher_user)

    def authenticate_other_teacher(self):
        self.client.force_authenticate(user=self.other_teacher_user)

    def authenticate_officer(self):
        self.client.force_authenticate(user=self.officer)

    def create_report(self, session=None):
        session = session or self.session

        return self.client.post(
            self.report_url,
            {
                "session": session.id,
                "topics_covered": "فصل اول",
                "homework_assigned": "تمرین اول",
                "absent_students_count": 2,
            },
            format="json",
        )

    def test_teacher_can_create_draft_report(self):
        self.authenticate_teacher()

        response = self.create_report()

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["status"], SessionReport.Status.DRAFT)
        self.assertFalse(response.data["is_late"])

        report = SessionReport.objects.get(session=self.session)

        self.assertEqual(report.status, SessionReport.Status.DRAFT)
        self.assertFalse(report.is_late)

    def test_teacher_cannot_create_report_for_another_teachers_class(self):
        self.authenticate_teacher()

        response = self.create_report(self.other_session)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertFalse(
            SessionReport.objects.filter(session=self.other_session).exists()
        )

    def test_teacher_cannot_create_report_before_assignment(self):
        session = ClassSession.objects.create(
            assigned_class=self.class_obj,
            session_number=2,
            held_at=timezone.now() - timedelta(days=2),
        )

        assignment = TeacherClassAssignment.objects.get(
            teacher=self.teacher,
            assigned_class=self.class_obj,
        )

        assignment.start_date = timezone.now().date()
        assignment.save()

        self.authenticate_teacher()

        response = self.create_report(session)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertFalse(SessionReport.objects.filter(session=session).exists())

    def test_teacher_cannot_create_duplicate_report(self):
        self.authenticate_teacher()

        first_response = self.create_report()

        self.assertEqual(
            first_response.status_code,
            status.HTTP_201_CREATED,
        )

        second_response = self.create_report()

        self.assertEqual(
            second_response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertEqual(
            SessionReport.objects.filter(session=self.session).count(),
            1,
        )

    def test_submit_report_within_48_hours_is_not_late(self):
        self.authenticate_teacher()

        self.session.held_at = timezone.now() - timedelta(hours=47)
        self.session.save()

        create_response = self.create_report()

        self.assertEqual(
            create_response.status_code,
            status.HTTP_201_CREATED,
        )

        report_id = create_response.data["id"]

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
        self.assertFalse(report.is_late)

    def test_submit_report_at_48_hours_is_not_late(self):
        self.authenticate_teacher()

        fixed_now = timezone.now()
        self.session.held_at = fixed_now - timedelta(hours=48)
        self.session.save()

        create_response = self.create_report()

        self.assertEqual(
            create_response.status_code,
            status.HTTP_201_CREATED,
        )

        report_id = create_response.data["id"]

        with self.subTest("submit exactly at deadline"):
            with patch("apps.reports.views.timezone.now", return_value=fixed_now):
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
        self.assertFalse(report.is_late)

    def test_submit_report_after_48_hours_is_marked_late(self):
        self.authenticate_teacher()

        self.session.held_at = timezone.now() - timedelta(hours=49)
        self.session.save()

        create_response = self.create_report()

        self.assertEqual(
            create_response.status_code,
            status.HTTP_201_CREATED,
        )

        report_id = create_response.data["id"]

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
        self.assertTrue(report.is_late)

    def test_rejected_report_can_be_resubmitted(self):
        self.authenticate_teacher()

        create_response = self.create_report()

        report_id = create_response.data["id"]

        self.client.post(
            reverse("report-submit", kwargs={"pk": report_id}),
        )

        report = SessionReport.objects.get(pk=report_id)

        report.status = SessionReport.Status.REJECTED
        report.rejection_reason = "اطلاعات ناقص است"
        report.save()

        response = self.client.post(
            reverse("report-submit", kwargs={"pk": report_id}),
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        report.refresh_from_db()

        self.assertEqual(
            report.status,
            SessionReport.Status.SUBMITTED,
        )
        self.assertIsNone(report.rejection_reason)

    def test_rejected_report_can_be_edited(self):
        self.authenticate_teacher()

        create_response = self.create_report()

        report_id = create_response.data["id"]

        report = SessionReport.objects.get(pk=report_id)

        report.status = SessionReport.Status.REJECTED
        report.rejection_reason = "لطفاً اصلاح شود"
        report.save()

        response = self.client.patch(
            reverse("report-detail", kwargs={"pk": report_id}),
            {
                "topics_covered": "سرفصل اصلاح شده",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        report.refresh_from_db()

        self.assertEqual(
            report.topics_covered,
            "سرفصل اصلاح شده",
        )
        self.assertEqual(
            report.status,
            SessionReport.Status.REJECTED,
        )

    def test_teacher_cannot_edit_submitted_report(self):
        self.authenticate_teacher()

        create_response = self.create_report()

        report_id = create_response.data["id"]

        self.client.post(
            reverse("report-submit", kwargs={"pk": report_id}),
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
            status.HTTP_400_BAD_REQUEST,
        )

        report = SessionReport.objects.get(pk=report_id)

        self.assertEqual(
            report.topics_covered,
            "فصل اول",
        )

    def test_teacher_cannot_edit_approved_report(self):
        self.authenticate_teacher()

        create_response = self.create_report()

        report_id = create_response.data["id"]

        self.client.post(
            reverse("report-submit", kwargs={"pk": report_id}),
        )

        report = SessionReport.objects.get(pk=report_id)

        report.status = SessionReport.Status.APPROVED
        report.save()

        response = self.client.patch(
            reverse("report-detail", kwargs={"pk": report_id}),
            {
                "topics_covered": "تغییر غیرمجاز",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        report.refresh_from_db()

        self.assertEqual(
            report.topics_covered,
            "فصل اول",
        )

    def test_teacher_cannot_directly_change_report_status(self):
        self.authenticate_teacher()

        create_response = self.create_report()

        report_id = create_response.data["id"]

        response = self.client.patch(
            reverse("report-detail", kwargs={"pk": report_id}),
            {
                "status": SessionReport.Status.APPROVED,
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
            SessionReport.Status.DRAFT,
        )

    def test_submitted_report_cannot_be_submitted_again(self):
        self.authenticate_teacher()

        create_response = self.create_report()

        report_id = create_response.data["id"]

        first_response = self.client.post(
            reverse("report-submit", kwargs={"pk": report_id}),
        )

        self.assertEqual(
            first_response.status_code,
            status.HTTP_200_OK,
        )

        second_response = self.client.post(
            reverse("report-submit", kwargs={"pk": report_id}),
        )

        self.assertEqual(
            second_response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_approved_report_cannot_be_submitted_again(self):
        self.authenticate_teacher()

        create_response = self.create_report()

        report_id = create_response.data["id"]

        report = SessionReport.objects.get(pk=report_id)

        report.status = SessionReport.Status.APPROVED
        report.save()

        response = self.client.post(
            reverse("report-submit", kwargs={"pk": report_id}),
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_teacher_cannot_approve_report(self):
        self.authenticate_teacher()

        create_response = self.create_report()

        report_id = create_response.data["id"]

        response = self.client.post(
            reverse("report-approve", kwargs={"pk": report_id}),
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_teacher_cannot_reject_report(self):
        self.authenticate_teacher()

        create_response = self.create_report()

        report_id = create_response.data["id"]

        response = self.client.post(
            reverse("report-reject", kwargs={"pk": report_id}),
            {
                "rejection_reason": "دلیل رد",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_teacher_can_only_see_own_class_reports(self):
        self.authenticate_teacher()

        own_response = self.create_report()

        self.assertEqual(
            own_response.status_code,
            status.HTTP_201_CREATED,
        )

        self.authenticate_other_teacher()

        other_response = self.create_report(self.other_session)

        self.assertEqual(
            other_response.status_code,
            status.HTTP_201_CREATED,
        )

        self.authenticate_teacher()

        response = self.client.get(self.report_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        returned_ids = [
            item["id"]
            for item in response.data["results"]
        ] if "results" in response.data else [
            item["id"]
            for item in response.data
        ]

        self.assertIn(
            own_response.data["id"],
            returned_ids,
        )

        self.assertNotIn(
            other_response.data["id"],
            returned_ids,
        )

    def test_teacher_cannot_access_another_teacher_report_detail(self):
        self.authenticate_other_teacher()

        response = self.create_report(self.other_session)

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        report_id = response.data["id"]

        self.authenticate_teacher()

        response = self.client.get(
            reverse("report-detail", kwargs={"pk": report_id}),
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND,
        )

    def test_unauthenticated_user_cannot_create_report(self):
        response = self.create_report()

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )