from datetime import timedelta

from django.db import models
from django.utils import timezone

from apps.users.models import Class, CustomUser


class ClassSession(models.Model):
    assigned_class = models.ForeignKey(
        Class,
        on_delete=models.CASCADE,
        related_name="sessions",
        verbose_name="کلاس",
    )
    session_number = models.PositiveIntegerField(
        verbose_name="شماره جلسه"
    )
    held_at = models.DateTimeField(
        verbose_name="زمان برگزاری جلسه"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["session_number"]
        unique_together = ("assigned_class", "session_number")

    def __str__(self):
        return f"{self.assigned_class.title} - جلسه {self.session_number}"


class SessionReport(models.Model):
    class Status(models.TextChoices):
        DRAFT = "DRAFT", "پیش‌نویس"
        SUBMITTED = "SUBMITTED", "ارسال شده"
        APPROVED = "APPROVED", "تایید شده"
        REJECTED = "REJECTED", "رد شده"

    session = models.OneToOneField(
        ClassSession,
        on_delete=models.CASCADE,
        related_name="report",
        verbose_name="جلسه",
    )

    topics_covered = models.TextField(
        verbose_name="سرفصل های تدریس شده"
    )

    homework_assigned = models.TextField(
        blank=True,
        null=True,
        verbose_name="تکالیف داده شده",
    )

    present_students_count = models.PositiveIntegerField(
        default=0,
        verbose_name="تعداد دانش آموزان حاضر",
    )

    absent_students_count = models.PositiveIntegerField(
        default=0,
        verbose_name="تعداد دانش آموزان غایب",
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
        verbose_name="وضعیت گزارش",
    )

    is_late = models.BooleanField(
        default=False,
        verbose_name="ثبت با تاخیر",
    )

    rejection_reason = models.TextField(
        blank=True,
        null=True,
        verbose_name="دلیل رد گزارش",
    )

    submitted_at = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name="زمان ارسال گزارش",
    )

    reviewed_at = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name="زمان بررسی گزارش",
    )

    reviewed_by = models.ForeignKey(
        CustomUser,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="reviewed_reports",
        verbose_name="بررسی شده توسط",
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def clean(self):
        if self.submitted_at:
            deadline = self.session.held_at + timedelta(hours=48)
            self.is_late = self.submitted_at > deadline

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return (
            f"گزارش جلسه {self.session.session_number} - "
            f"{self.get_status_display()}"
        )