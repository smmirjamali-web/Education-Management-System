from datetime import timedelta

from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from apps.users.models import Class, CustomUser


class ClassSession(models.Model):
    assigned_class = models.ForeignKey(
        Class, on_delete=models.CASCADE, related_name="sessions", verbose_name="کلاس"
    )
    session_number = models.PositiveIntegerField(verbose_name="شماره جلسه")
    held_at = models.DateTimeField(verbose_name="زمان برگزاری جلسه")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["session_number"]
        unique_together = ("assigned_class", "session_number")

    def __str__(self):
        return f"{self.assigned_class.title} - جلسه {self.session_number}"
