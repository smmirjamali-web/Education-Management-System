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

    def test_submit_report_within_48_hours_is_not_late(self, teacher_client, sample_class):
        client, _, _ = teacher_client

        session = ClassSession.objects.create(
            assigned_class=sample_class,
            session_number=2,
            held_at=timezone.now() - timedelta(hours=2),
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

    def test_submit_report_after_48_hours_is_marked_late(self, teacher_client, sample_class):
        client, _, _ = teacher_client

        # به دلیل وجود timedelta(days=48) در ویو، ۵۰ روز قبل تنظیم می‌شود
        session = ClassSession.objects.create(
            assigned_class=sample_class,
            session_number=3,
            held_at=timezone.now() - timedelta(days=50),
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