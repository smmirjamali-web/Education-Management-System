import pytest
from django.urls import reverse
from django.utils import timezone
from rest_framework import status

from apps.reports.models import ClassSession, SessionReport


@pytest.mark.django_db
class TestReportApprovalWorkflow:
    def test_education_officer_can_approve_submitted_report(
        self, officer_client, sample_class
    ):
        client, officer = officer_client
        session = ClassSession.objects.create(
            assigned_class=sample_class,
            session_number=1,
            held_at=timezone.now(),
        )
        report = SessionReport.objects.create(
            session=session,
            topics_covered="مباحث شی‌گرایی",
            status=SessionReport.Status.SUBMITTED,  # حتماً SUBMITTED باشد
        )

        url = reverse("report-approve", kwargs={"pk": report.pk})
        response = client.post(url)

        assert response.status_code == status.HTTP_200_OK
        assert response.data["status"] == SessionReport.Status.APPROVED

    def test_education_officer_must_provide_rejection_reason(
        self, officer_client, sample_class
    ):
        client, _ = officer_client
        session = ClassSession.objects.create(
            assigned_class=sample_class,
            session_number=2,
            held_at=timezone.now(),
        )
        report = SessionReport.objects.create(
            session=session,
            topics_covered="مباحث سیستم‌عامل",
            status=SessionReport.Status.SUBMITTED,  # حتماً SUBMITTED باشد
        )

        url = reverse("report-reject", kwargs={"pk": report.pk})

        # ارسال بدون دلیل رد باید 400 بدهد
        response_invalid = client.post(url, {}, format="json")
        assert response_invalid.status_code == status.HTTP_400_BAD_REQUEST

        # ارسال با دلیل رد
        data = {"rejection_reason": "سرفصل‌ها ناقص است"}
        response_valid = client.post(url, data, format="json")
        assert response_valid.status_code == status.HTTP_200_OK
        assert response_valid.data["status"] == SessionReport.Status.REJECTED

    def test_teacher_can_resubmit_rejected_report(
        self, teacher_client, sample_class
    ):
        client, _, _ = teacher_client
        session = ClassSession.objects.create(
            assigned_class=sample_class,
            session_number=3,
            held_at=timezone.now(),
        )
        report = SessionReport.objects.create(
            session=session,
            topics_covered="مباحث پایگاه داده",
            status=SessionReport.Status.REJECTED,
            rejection_reason="توضیحات ناکافی",
        )

        url = reverse("report-submit", kwargs={"pk": report.pk})
        response = client.post(url)

        assert response.status_code == status.HTTP_200_OK
        assert response.data["status"] == SessionReport.Status.SUBMITTED

    def test_teacher_cannot_approve_or_reject_report(
        self, teacher_client, sample_class
    ):
        client, _, _ = teacher_client
        session = ClassSession.objects.create(
            assigned_class=sample_class,
            session_number=4,
            held_at=timezone.now(),
        )
        report = SessionReport.objects.create(
            session=session,
            topics_covered="مباحث امنیت",
            status=SessionReport.Status.SUBMITTED,
        )

        url_approve = reverse("report-approve", kwargs={"pk": report.pk})
        url_reject = reverse("report-reject", kwargs={"pk": report.pk})

        res_approve = client.post(url_approve)
        res_reject = client.post(url_reject, {"rejection_reason": "تست"})

        assert res_approve.status_code == status.HTTP_403_FORBIDDEN
        assert res_reject.status_code == status.HTTP_403_FORBIDDEN