from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone
from rest_framework import status

from apps.reports.models import ClassSession, SessionReport


@pytest.mark.django_db
class TestSessionReportWorkflow:
    def test_teacher_can_create_draft_report(self, teacher_client, sample_class):
        client, _, _ = teacher_client

        session = ClassSession.objects.create(
            assigned_class=sample_class,
            session_number=1,
            held_at=timezone.now(),
        )

        url = reverse("report-list")
        data = {
            "session": session.id,
            "topics_covered": "آموزش تست‌نویسی با pytest",
            "homework_assigned": "نوشتن تست‌های فاز ۳",
            "absent_students_count": 0,
        }

        response = client.post(url, data, format="json")

        assert response.status_code == status.HTTP_201_CREATED
        assert response.data["status"] == SessionReport.Status.DRAFT
        assert response.data["is_late"] is False

    def test_teacher_cannot_create_duplicate_report(self, teacher_client, sample_class):
        client, _, _ = teacher_client

        session = ClassSession.objects.create(
            assigned_class=sample_class,
            session_number=2,
            held_at=timezone.now(),
        )

        SessionReport.objects.create(
            session=session,
            topics_covered="گزارش اول",
            status=SessionReport.Status.DRAFT,
        )

        url = reverse("report-list")
        data = {
            "session": session.id,
            "topics_covered": "گزارش دوم",
            "homework_assigned": "",
            "absent_students_count": 0,
        }

        response = client.post(url, data, format="json")

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_submit_report_within_48_hours_is_not_late(
        self, teacher_client, sample_class
    ):
        client, _, _ = teacher_client

        session = ClassSession.objects.create(
            assigned_class=sample_class,
            session_number=3,
            held_at=timezone.now() - timedelta(hours=47),
        )

        report = SessionReport.objects.create(
            session=session,
            topics_covered="تست ۴۸ ساعت",
            status=SessionReport.Status.DRAFT,
        )

        url = reverse("report-submit", kwargs={"pk": report.pk})
        response = client.post(url)

        assert response.status_code == status.HTTP_200_OK
        assert response.data["status"] == SessionReport.Status.SUBMITTED
        assert response.data["is_late"] is False

    def test_submit_report_after_48_hours_is_marked_late(
        self, teacher_client, sample_class
    ):
        client, _, _ = teacher_client

        session = ClassSession.objects.create(
            assigned_class=sample_class,
            session_number=4,
            held_at=timezone.now() - timedelta(hours=50),
        )

        report = SessionReport.objects.create(
            session=session,
            topics_covered="تست تاخیر",
            status=SessionReport.Status.DRAFT,
        )

        url = reverse("report-submit", kwargs={"pk": report.pk})
        response = client.post(url)

        assert response.status_code == status.HTTP_200_OK
        assert response.data["status"] == SessionReport.Status.SUBMITTED
        assert response.data["is_late"] is True

    def test_rejected_report_can_be_resubmitted(self, teacher_client, sample_class):
        client, _, _ = teacher_client

        session = ClassSession.objects.create(
            assigned_class=sample_class,
            session_number=5,
            held_at=timezone.now() - timedelta(hours=1),
        )

        report = SessionReport.objects.create(
            session=session,
            topics_covered="گزارش اولیه",
            status=SessionReport.Status.REJECTED,
            rejection_reason="نیاز به اصلاح",
        )

        url = reverse("report-submit", kwargs={"pk": report.pk})
        response = client.post(url)

        assert response.status_code == status.HTTP_200_OK
        assert response.data["status"] == SessionReport.Status.SUBMITTED
        assert response.data["is_late"] is False

    def test_submitted_report_cannot_be_submitted_again(
        self, teacher_client, sample_class
    ):
        client, _, _ = teacher_client

        session = ClassSession.objects.create(
            assigned_class=sample_class,
            session_number=6,
            held_at=timezone.now(),
        )

        report = SessionReport.objects.create(
            session=session,
            topics_covered="گزارش ارسال شده",
            status=SessionReport.Status.SUBMITTED,
            submitted_at=timezone.now(),
        )

        url = reverse("report-submit", kwargs={"pk": report.pk})
        response = client.post(url)

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_approved_report_cannot_be_submitted_again(
        self, teacher_client, sample_class
    ):
        client, _, _ = teacher_client

        session = ClassSession.objects.create(
            assigned_class=sample_class,
            session_number=7,
            held_at=timezone.now(),
        )

        report = SessionReport.objects.create(
            session=session,
            topics_covered="گزارش تایید شده",
            status=SessionReport.Status.APPROVED,
            submitted_at=timezone.now(),
        )

        url = reverse("report-submit", kwargs={"pk": report.pk})
        response = client.post(url)

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_teacher_cannot_approve_report(self, teacher_client, sample_class):
        client, _, _ = teacher_client

        session = ClassSession.objects.create(
            assigned_class=sample_class,
            session_number=8,
            held_at=timezone.now(),
        )

        report = SessionReport.objects.create(
            session=session,
            topics_covered="گزارش قابل تایید",
            status=SessionReport.Status.SUBMITTED,
            submitted_at=timezone.now(),
        )

        url = reverse("report-approve", kwargs={"pk": report.pk})
        response = client.post(url)

        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_teacher_cannot_reject_report(self, teacher_client, sample_class):
        client, _, _ = teacher_client

        session = ClassSession.objects.create(
            assigned_class=sample_class,
            session_number=9,
            held_at=timezone.now(),
        )

        report = SessionReport.objects.create(
            session=session,
            topics_covered="گزارش قابل رد",
            status=SessionReport.Status.SUBMITTED,
            submitted_at=timezone.now(),
        )

        url = reverse("report-reject", kwargs={"pk": report.pk})
        response = client.post(
            url,
            {"rejection_reason": "دلیل تست"},
            format="json",
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_teacher_cannot_directly_change_report_status(
        self, teacher_client, sample_class
    ):
        client, _, _ = teacher_client

        session = ClassSession.objects.create(
            assigned_class=sample_class,
            session_number=10,
            held_at=timezone.now(),
        )

        report = SessionReport.objects.create(
            session=session,
            topics_covered="گزارش تست",
            status=SessionReport.Status.DRAFT,
        )

        url = reverse("report-detail", kwargs={"pk": report.pk})
        response = client.patch(
            url,
            {"status": SessionReport.Status.APPROVED},
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK

        report.refresh_from_db()
        assert report.status == SessionReport.Status.DRAFT

    def test_unauthenticated_user_cannot_create_report(self, api_client, sample_class):
        session = ClassSession.objects.create(
            assigned_class=sample_class,
            session_number=11,
            held_at=timezone.now(),
        )

        url = reverse("report-list")
        data = {
            "session": session.id,
            "topics_covered": "گزارش تست",
            "homework_assigned": "",
            "absent_students_count": 0,
        }

        response = api_client.post(url, data, format="json")

        assert response.status_code == status.HTTP_401_UNAUTHORIZED
