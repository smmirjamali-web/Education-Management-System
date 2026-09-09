from datetime import date

from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class SoftDeleteManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(is_deleted=False)


class SoftDeleteModel(models.Model):
    is_deleted = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(null=True, blank=True)

    objects = SoftDeleteManager()
    all_objects = models.Manager()

    class Meta:
        abstract = True

    def soft_delete(self):
        from django.utils import timezone

        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.save()


class CustomUser(AbstractUser):
    class Role(models.TextChoices):
        TEACHER = "teacher", "Teacher"
        EDUCATION_OFFICER = "education_officer", "Education_Officer"
        FINANCE_OFFICER = "finance_officer", "Finance_Officer"

    role = models.CharField(max_length=30, choices=Role.choices)

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"


class Teacher(SoftDeleteModel):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="teacher_profile",
    )
    phone = models.CharField(max_length=15)
    emergency_phone = models.CharField(max_length=15)

    def __str__(self):
        return self.user.get_full_name() or self.user.username


class School(SoftDeleteModel):
    name = models.CharField(max_length=100, verbose_name="نام مدرسه")
    address = models.TextField(verbose_name="آدرس")
    postal_code = models.CharField(
        max_length=10,
        unique=True,
        verbose_name="کد پستی",
        help_text="کد پستی 10 رقمی و یکتا",
    )

    class Meta:
        verbose_name = "مدرسه"
        verbose_name_plural = "مدرسه ها"

    def __str__(self):
        return self.name


class AcademicTerm(SoftDeleteModel):
    class TermType(models.TextChoices):
        REGULAR = "regular", "Regular"
        SUMMER = "summer", "Summer"

    title = models.CharField(max_length=50)
    term_type = models.CharField(
        max_length=10,
        choices=TermType.choices,
        default=TermType.REGULAR,
    )
    start_date = models.DateField()
    end_date = models.DateField()

    def clean(self):
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValidationError("تاریخ پایان ترم نمی‌تواند قبل از تاریخ شروع باشد.")

    def __str__(self):
        return f"{self.title} ({self.get_term_type_display()})"


class Class(SoftDeleteModel):
    class DurationChoices(models.IntegerChoices):
        MIN_60 = 60, "60 Minutes"
        MIN_90 = 90, "90 Minutes"
        MIN_120 = 120, "120 Minutes"

    title = models.CharField(max_length=50)
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name="classes")
    academic_term = models.ForeignKey(
        AcademicTerm, on_delete=models.CASCADE, related_name="classes"
    )
    session_duration = models.IntegerField(
        choices=DurationChoices.choices,
        default=DurationChoices.MIN_90,
        help_text="مدت زمان هر جلسه به دقیقه (۶۰، ۹۰ یا ۱۲۰)",
    )

    def __str__(self):
        return f"{self.title} - {self.school.name}"


class TeacherClassAssignment(SoftDeleteModel):
    teacher = models.ForeignKey(
        Teacher,
        on_delete=models.CASCADE,
        related_name="assignments",
    )
    assigned_class = models.ForeignKey(
        Class,
        on_delete=models.CASCADE,
        related_name="assignments",
    )
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)

    def clean(self):
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValidationError("تاریخ پایان همکاری نمی‌تواند قبل از تاریخ شروع باشد.")

        if self.start_date and self.assigned_class_id:
            overlapping = TeacherClassAssignment.objects.filter(
                assigned_class=self.assigned_class_id
            ).exclude(pk=self.pk)

            for other in overlapping:
                if self.end_date and self.end_date < other.start_date:
                    continue

                if other.end_date and other.end_date < self.start_date:
                    continue

                raise ValidationError(
                    "این بازه زمانی با assignment دیگری برای همین کلاس هم‌پوشانی دارد."
                )

    def __str__(self):
        return (
            f"{self.teacher} -> {self.assigned_class} "
            f"({self.start_date} to {self.end_date or 'Present'})"
        )

class TeacherHourlyRate(SoftDeleteModel):
    teacher = models.ForeignKey(
        Teacher,
        on_delete=models.CASCADE,
        related_name="hourly_rates",
    )
    academic_term = models.ForeignKey(
        AcademicTerm,
        on_delete=models.CASCADE,
        related_name="hourly_rates",
    )
    hourly_rate = models.DecimalField(
        max_digits=12,
        decimal_places=0,
        validators=[
            MinValueValidator(0),
        ],
        help_text="نرخ حق‌التدریس بر اساس جلسه ۹۰ دقیقه‌ای",
    )

    class Meta:
        unique_together = ("teacher", "academic_term")

    def __str__(self):
        return (
            f"{self.teacher} — "
            f"{self.academic_term.title}: "
            f"{self.hourly_rate}"
        )


class TeacherMonthlyPayroll(SoftDeleteModel):
    teacher = models.ForeignKey(
        Teacher,
        on_delete=models.CASCADE,
        related_name="payrolls",
    )
    year = models.PositiveIntegerField()
    month = models.PositiveIntegerField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(12),
        ],
    )
    count_60 = models.PositiveIntegerField(default=0)
    count_90 = models.PositiveIntegerField(default=0)
    count_120 = models.PositiveIntegerField(default=0)
    gross_amount = models.DecimalField(
        max_digits=14,
        decimal_places=0,
        default=0,
    )
    is_paid = models.BooleanField(default=False)
    paid_at = models.DateTimeField(null=True, blank=True)
    calculated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("teacher", "year", "month")
        ordering = ["-year", "-month", "teacher"]

    def __str__(self):
        return (
            f"{self.teacher} — "
            f"{self.year}/{self.month}: "
            f"{self.gross_amount}"
        )