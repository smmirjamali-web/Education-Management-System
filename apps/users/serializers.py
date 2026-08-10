from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from apps.users.models import (
    AcademicTerm,
    Class,
    CustomUser,
    School,
    Teacher,
    TeacherClassAssignment,
)


# --- JWT Token Serializer ---
class CustomTokenSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["role"] = user.role
        token["username"] = user.username
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        data["role"] = self.user.role
        data["username"] = self.user.username
        data["full_name"] = self.user.get_full_name() or self.user.username
        return data


# --- Teacher Profile Serializer ---
class TeacherProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Teacher
        fields = ["id", "phone", "emergency_phone"]


# --- User Serializer (برای اندپوینت /api/users/me/) ---
class UserSerializer(serializers.ModelSerializer):
    teacher_profile = TeacherProfileSerializer(read_only=True)

    class Meta:
        model = CustomUser
        fields = [
            "id",
            "username",
            "first_name",
            "last_name",
            "email",
            "role",
            "teacher_profile",
        ]
        read_only_fields = ["id", "role"]


# --- Base Data Models Serializers (فاز ۱ و ۲) ---
class SchoolSerializer(serializers.ModelSerializer):
    class Meta:
        model = School
        fields = ["id", "name", "address"]


class AcademicTermSerializer(serializers.ModelSerializer):
    term_type_display = serializers.CharField(
        source="get_term_type_display", read_only=True
    )

    class Meta:
        model = AcademicTerm
        fields = [
            "id",
            "title",
            "term_type",
            "term_type_display",
            "start_date",
            "end_date",
        ]

    def validate(self, attrs):
        start_date = attrs.get("start_date") or getattr(
            self.instance, "start_date", None
        )
        end_date = attrs.get("end_date") or getattr(self.instance, "end_date", None)
        if start_date and end_date and end_date < start_date:
            raise serializers.ValidationError(
                {"end_date": "تاریخ پایان ترم نمی‌تواند قبل از تاریخ شروع باشد."}
            )
        return attrs


class ClassSerializer(serializers.ModelSerializer):
    school_name = serializers.CharField(source="school.name", read_only=True)
    academic_term_title = serializers.CharField(
        source="academic_term.title", read_only=True
    )

    class Meta:
        model = Class
        fields = [
            "id",
            "title",
            "school",
            "school_name",
            "academic_term",
            "academic_term_title",
            "session_duration",
        ]


class TeacherClassAssignmentSerializer(serializers.ModelSerializer):
    teacher_name = serializers.CharField(
        source="teacher.user.get_full_name", read_only=True
    )
    class_title = serializers.CharField(source="assigned_class.title", read_only=True)

    class Meta:
        model = TeacherClassAssignment
        fields = [
            "id",
            "teacher",
            "teacher_name",
            "assigned_class",
            "class_title",
            "start_date",
            "end_date",
        ]

    def validate(self, attrs):
        start_date = attrs.get("start_date") or getattr(
            self.instance, "start_date", None
        )
        end_date = attrs.get("end_date") or getattr(self.instance, "end_date", None)
        if start_date and end_date and end_date < start_date:
            raise serializers.ValidationError(
                {"end_date": "تاریخ پایان همکاری نمی‌تواند قبل از تاریخ شروع باشد."}
            )
        return attrs
