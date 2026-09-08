from datetime import date

from django.db.models import Q
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from apps.users.models import (
    AcademicTerm,
    Class,
    CustomUser,
    School,
    Teacher,
    TeacherClassAssignment,
    TeacherHourlyRate,
    TeacherMonthlyPayroll,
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


# --- User Serializer ---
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


# --- Base Data Models Serializers ---
class SchoolSerializer(serializers.ModelSerializer):
    class Meta:
        model = School
        fields = ["id", "name", "address", "postal_code"]

    def validate_postal_code(self, value):
        if not value.isdigit() or len(value) != 10:
            raise serializers.ValidationError(
                "کد پستی باید دقیقا یک عدد 10 رقمی باشد."
            )
        return value


class AcademicTermSerializer(serializers.ModelSerializer):
    term_type_display = serializers.CharField(
        source="get_term_type_display",
        read_only=True,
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
        start_date = attrs.get("start_date") or (
            self.instance.start_date if self.instance else None
        )
        end_date = attrs.get("end_date") or (
            self.instance.end_date if self.instance else None
        )

        if start_date and end_date and end_date < start_date:
            raise serializers.ValidationError(
                {"end_date": "تاریخ پایان ترم نمی‌تواند قبل از تاریخ شروع باشد."}
            )

        overlapping_terms = AcademicTerm.objects.filter(
            start_date__lte=end_date,
            end_date__gte=start_date,
        )

        if self.instance:
            overlapping_terms = overlapping_terms.exclude(
                pk=self.instance.pk
            )

        if overlapping_terms.exists():
            raise serializers.ValidationError(
                "بازه زمانی این ترم با ترم دیگری هم‌پوشانی دارد."
            )

        return attrs


class ClassSerializer(serializers.ModelSerializer):
    school_name = serializers.ReadOnlyField(source="school.name")
    term_title = serializers.ReadOnlyField(source="academic_term.title")
    current_teacher = serializers.SerializerMethodField()

    class Meta:
        model = Class
        fields = [
            "id",
            "title",
            "school",
            "school_name",
            "academic_term",
            "term_title",
            "session_duration",
            "current_teacher",
        ]

    def get_current_teacher(self, obj):
        today = date.today()

        assignment = (
            obj.assignments.filter(start_date__lte=today)
            .filter(
                Q(end_date__isnull=True) | Q(end_date__gte=today)
            )
            .first()
        )

        if assignment and assignment.teacher:
            user = assignment.teacher.user
            return {
                "id": assignment.teacher.id,
                "name": user.get_full_name() or user.username,
                "phone": assignment.teacher.phone,
            }

        return None

    def validate_session_duration(self, value):
        if value not in [60, 90, 120]:
            raise serializers.ValidationError(
                "مدت زمان جلسه فقط می‌تواند ۶۰، ۹۰ یا ۱۲۰ دقیقه باشد."
            )

        return value


class TeacherClassAssignmentSerializer(serializers.ModelSerializer):
    teacher_name = serializers.SerializerMethodField()
    class_title = serializers.ReadOnlyField(
        source="assigned_class.title"
    )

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

    def get_teacher_name(self, obj):
        if obj.teacher and obj.teacher.user:
            return obj.teacher.user.get_full_name() or obj.teacher.user.username
        return ""

    def validate(self, attrs):
        assigned_class = attrs.get("assigned_class") or (
            self.instance.assigned_class if self.instance else None
        )
        start_date = attrs.get("start_date") or (
            self.instance.start_date if self.instance else None
        )
        end_date = attrs.get("end_date") or (
            self.instance.end_date if self.instance else None
        )

        if start_date and end_date and end_date < start_date:
            raise serializers.ValidationError(
                {"end_date": "تاریخ پایان نمی‌تواند قبل از تاریخ شروع باشد."}
            )

        if assigned_class and assigned_class.academic_term:
            term = assigned_class.academic_term

            if start_date < term.start_date:
                raise serializers.ValidationError(
                    {
                        "start_date": (
                            f"تاریخ شروع انتساب نمی‌تواند قبل از شروع ترم "
                            f"({term.start_date}) باشد."
                        )
                    }
                )

            if end_date and term.end_date and end_date > term.end_date:
                raise serializers.ValidationError(
                    {
                        "end_date": (
                            f"تاریخ پایان انتساب نمی‌تواند بعد از پایان ترم "
                            f"({term.end_date}) باشد."
                        )
                    }
                )

        assignments = TeacherClassAssignment.objects.filter(
            assigned_class=assigned_class
        )

        if self.instance:
            assignments = assignments.exclude(pk=self.instance.pk)

        for assign in assignments:
            assign_end = assign.end_date or date.max
            current_end = end_date or date.max

            if (
                start_date <= assign_end
                and assign.start_date <= current_end
            ):
                raise serializers.ValidationError(
                    "بازه زمانی این انتساب با انتساب دیگری برای همین کلاس "
                    "هم‌پوشانی دارد."
                )

        return attrs


class TeacherListSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()
    username = serializers.ReadOnlyField(source="user.username")
    email = serializers.ReadOnlyField(source="user.email")

    class Meta:
        model = Teacher
        fields = [
            "id",
            "username",
            "full_name",
            "email",
            "phone",
            "emergency_phone",
        ]

    def get_full_name(self, obj):
        if obj.user:
            return obj.user.get_full_name() or obj.user.username
        return ""


# --- Phase 4: Teacher Hourly Rate ---
class TeacherHourlyRateSerializer(serializers.ModelSerializer):
    teacher_name = serializers.CharField(
        source="teacher.user.get_full_name",
        read_only=True,
    )
    term_title = serializers.CharField(
        source="academic_term.title",
        read_only=True,
    )

    class Meta:
        model = TeacherHourlyRate
        fields = [
            "id",
            "teacher",
            "teacher_name",
            "academic_term",
            "term_title",
            "hourly_rate",
        ]

    def validate_hourly_rate(self, value):
        if value < 0:
            raise serializers.ValidationError(
                "نرخ حق‌التدریس نمی‌تواند منفی باشد."
            )

        return value


# --- Phase 4: Monthly Payroll ---
class TeacherMonthlyPayrollSerializer(serializers.ModelSerializer):
    teacher_name = serializers.CharField(
        source="teacher.user.get_full_name",
        read_only=True,
    )

    class Meta:
        model = TeacherMonthlyPayroll
        fields = [
            "id",
            "teacher",
            "teacher_name",
            "year",
            "month",
            "count_60",
            "count_90",
            "count_120",
            "gross_amount",
            "is_paid",
            "paid_at",
            "calculated_at",
        ]
        read_only_fields = [
            "id",
            "teacher",
            "teacher_name",
            "year",
            "month",
            "count_60",
            "count_90",
            "count_120",
            "gross_amount",
            "is_paid",
            "paid_at",
            "calculated_at",
        ]

    def validate_month(self, value):
        if value < 1 or value > 12:
            raise serializers.ValidationError(
                "ماه باید بین 1 تا 12 باشد."
            )

        return value