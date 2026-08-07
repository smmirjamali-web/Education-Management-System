from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    class Role(models.TextChoices):
        TEACHER = "teacher", "Teacher"
        EDUCATION_OFFICER = "education_officer", "Education_Officer"
        FINANCE_OFFICER = "finance_officer", "Finance_Officer"

    role = models.CharField(max_length=30, choices=Role.choices)

    def __str__(self):
        return self.username


class School(models.Model):
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name


class Teacher(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="teacher",
    )
    phone = models.CharField(max_length=15)
    emergency_phone = models.CharField(max_length=15)
    school = models.ForeignKey(
        School, on_delete=models.CASCADE, related_name="teachers"
    )

    def __str__(self):
        return self.user.get_full_name() or self.user.username


class AcademicTerm(models.Model):
    title = models.CharField(max_length=25)
    start_date = models.DateField()
    end_date = models.DateField()

    def __str__(self):
        return self.title


class Class(models.Model):
    title = models.CharField(max_length=25)
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name="classes")
    academic_term = models.ForeignKey(
        AcademicTerm, on_delete=models.CASCADE, related_name="classes"
    )
    teacher = models.ForeignKey(
        Teacher, on_delete=models.CASCADE, related_name="classes"
    )

    def __str__(self):
        return self.title
