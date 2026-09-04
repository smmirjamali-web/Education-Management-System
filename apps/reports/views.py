from datetime import timedelta

from django.db import models
from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.users.models import TeacherClassAssignment

from .filters import SessionReportFilter
from .models import ClassSession, SessionReport
from .permissions import IsEducationOfficer, IsTeacher, IsTeacherOrEducationOfficer
from .serializers import ClassSessionSerializer, SessionReportSerializer


class ClassSessionViewSet(viewsets.ModelViewSet):
    queryset = ClassSession.objects.all()
    serializer_class = ClassSessionSerializer
    permission_classes = [IsAuthenticated, IsEducationOfficer]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["assigned_class"]


class SessionReportViewSet(viewsets.ModelViewSet):
    serializer_class = SessionReportSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_class = SessionReportFilter

    def get_permissions(self):
        if self.action in ["create", "submit", "update", "partial_update"]:
            permission_classes = [IsAuthenticated, IsTeacher]
        elif self.action in ["approve", "reject"]:
            permission_classes = [IsAuthenticated, IsEducationOfficer]
        else:
            permission_classes = [IsAuthenticated, IsTeacherOrEducationOfficer]

        return [permission() for permission in permission_classes]

    def get_queryset(self):
        user = self.request.user

        if not user or not user.is_authenticated:
            return SessionReport.objects.none()

        role = str(getattr(user, "role", "")).strip().lower()

        if role in ["education_officer", "educationofficer"] or user.is_superuser:
            return SessionReport.objects.all().order_by("-created_at")

        if role == "teacher":
            teacher_profile = getattr(user, "teacher_profile", None)

            if teacher_profile:
                return (
                    SessionReport.objects.filter(
                        session__assigned_class__assignments__teacher=teacher_profile
                    )
                    .distinct()
                    .order_by("-created_at")
                )

        return SessionReport.objects.none()

    def _teacher_is_responsible_for_session(self, teacher, session):
        session_date = session.held_at.date()

        return (
            TeacherClassAssignment.objects.filter(
                teacher=teacher,
                assigned_class=session.assigned_class,
                start_date__lte=session_date,
            )
            .filter(
                models.Q(end_date__isnull=True) | models.Q(end_date__gte=session_date)
            )
            .exists()
        )

    def perform_create(self, serializer):
        teacher = self.request.user.teacher_profile
        session = serializer.validated_data["session"]

        if not self._teacher_is_responsible_for_session(teacher, session):
            raise PermissionDenied("شما مسئول این کلاس در تاریخ برگزاری جلسه نیستید.")

        serializer.save(status=SessionReport.Status.DRAFT)

    def update(self, request, *args, **kwargs):
        report = self.get_object()

        if report.status not in [
            SessionReport.Status.DRAFT,
            SessionReport.Status.REJECTED,
        ]:
            return Response(
                {"detail": "تنها گزارش‌های پیش‌نویس یا ردشده قابل ویرایش هستند."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return super().update(request, *args, **kwargs)

    @action(detail=True, methods=["post"])
    def submit(self, request, pk=None):
        report = self.get_object()
        teacher = request.user.teacher_profile

        if not self._teacher_is_responsible_for_session(teacher, report.session):
            return Response(
                {"detail": "شما مسئول این کلاس در تاریخ برگزاری جلسه نیستید."},
                status=status.HTTP_403_FORBIDDEN,
            )

        if report.status not in [
            SessionReport.Status.DRAFT,
            SessionReport.Status.REJECTED,
        ]:
            return Response(
                {"detail": "تنها گزارش‌های پیش‌نویس یا ردشده قابل ارسال مجدد هستند."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        now = timezone.now()
        deadline = report.session.held_at + timedelta(hours=48)

        report.submitted_at = now
        report.is_late = now > deadline
        report.status = SessionReport.Status.SUBMITTED
        report.rejection_reason = None
        report.save()

        return Response(
            SessionReportSerializer(report).data,
            status=status.HTTP_200_OK,
        )

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        report = self.get_object()

        if report.status != SessionReport.Status.SUBMITTED:
            return Response(
                {"detail": "تنها گزارش‌های ارسال‌شده قابل تایید هستند."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        report.status = SessionReport.Status.APPROVED
        report.reviewed_at = timezone.now()
        report.reviewed_by = request.user
        report.save()

        return Response(
            SessionReportSerializer(report).data,
            status=status.HTTP_200_OK,
        )

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        reason = request.data.get("rejection_reason")

        if not reason:
            return Response(
                {"detail": "لطفاً دلیل رد گزارش را ارائه دهید."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        report = self.get_object()

        if report.status != SessionReport.Status.SUBMITTED:
            return Response(
                {"detail": "تنها گزارش‌های ارسال‌شده قابل رد هستند."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        report.status = SessionReport.Status.REJECTED
        report.rejection_reason = reason
        report.reviewed_at = timezone.now()
        report.reviewed_by = request.user
        report.save()

        return Response(
            SessionReportSerializer(report).data,
            status=status.HTTP_200_OK,
        )
