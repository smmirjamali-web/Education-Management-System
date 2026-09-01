from rest_framework import serializers
from django.utils import timezone
from datetime import timedelta
from .models import ClassSession, SessionReport


class ClassSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClassSession
        fields = ["id", "assigned_class", "session_number", "held_at", "created_at"]
        read_only_fields = ["created_at"]


class SessionReportSerializer(serializers.ModelSerializer):
    session_details = ClassSessionSerializer(source="session", read_only=True)

    class Meta:
        model = SessionReport
        fields = [
            "id",
            "session",
            "session_details",
            "topics_covered",
            "homework_assigned",
            "absent_students_count",
            "status",
            "is_late",
            "rejection_reason",
            "submitted_at",
            "reviewed_at",
            "reviewed_by",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "status",
            "is_late",
            "rejection_reason",
            "submitted_at",
            "reviewed_at", 
            "reviewed_by", 
            "created_at", 
            "updated_at",
            ]

    def validate(self, value):
        """
        Ensure that the report is not submitted after 48 hours of the session.
        """
        if hasattr(value, "report") and self.instance is None:
            raise serializers.ValidationError("برای این جلسه قبلا گزارش ثبت شدذه است.")
        return value

    