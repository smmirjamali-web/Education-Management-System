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


