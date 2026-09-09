from django.shortcuts import render
from django.utils import timezone
from rest_framework import generics, status, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView

from .models import (
    AcademicTerm,
    Class,
    School,
    Teacher,
    TeacherClassAssignment,
    TeacherHourlyRate,
    TeacherMonthlyPayroll,
)
from .payroll import calculate_teacher_payroll
from .permissions import (
    IsEducationOfficer,
    IsEducationOfficerOrFinanceOfficer,
    IsFinanceOfficer,
    IsTeacher,
)
from .serializers import (
    AcademicTermSerializer,
    ClassSerializer,
    CustomTokenSerializer,
    SchoolSerializer,
    TeacherClassAssignmentSerializer,
    TeacherHourlyRateSerializer,
    TeacherListSerializer,
    TeacherMonthlyPayrollSerializer,
    UserSerializer,
)


class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenSerializer


class UserMeView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user


class TeacherViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Teacher.objects.all()
    serializer_class = TeacherListSerializer

    def get_permissions(self):
        return [
            IsAuthenticated(),
            IsEducationOfficerOrFinanceOfficer(),
        ]


# --- School ViewSet ---
class SchoolViewSet(viewsets.ModelViewSet):
    queryset = School.objects.all()
    serializer_class = SchoolSerializer
    permission_classes = [IsAuthenticated, IsEducationOfficer]


# --- AcademicTerm ViewSet ---
class AcademicTermViewSet(viewsets.ModelViewSet):
    queryset = AcademicTerm.objects.all()
    serializer_class = AcademicTermSerializer

    def get_permissions(self):
        if self.action in ["list", "retrieve"]:
            return [
                IsAuthenticated(),
                IsEducationOfficerOrFinanceOfficer(),
            ]

        return [
            IsAuthenticated(),
            IsEducationOfficer(),
        ]


# --- Class ViewSet ---
class ClassViewSet(viewsets.ModelViewSet):
    serializer_class = ClassSerializer
    permission_classes = [
        IsAuthenticated,
        IsEducationOfficer,
    ]

    def get_queryset(self):
        user = self.request.user

        # مربی فقط کلاس‌های خودش را می‌بیند
        if hasattr(user, "role") and user.role == "teacher":
            teacher = getattr(
                user,
                "teacher_profile",
                None,
            )

            if teacher:
                return Class.objects.filter(assignments__teacher=teacher).distinct()

            return Class.objects.none()

        # مسئول آموزش همه کلاس‌ها را می‌بیند
        return Class.objects.all()

    def get_permissions(self):
        # مربی فقط می‌تواند لیست و جزئیات کلاس‌های خودش را ببیند
        if self.action in ["list", "retrieve"]:
            return [IsAuthenticated()]

        return [
            IsAuthenticated(),
            IsEducationOfficer(),
        ]


# --- TeacherClassAssignment ViewSet ---
class TeacherClassAssignmentViewSet(viewsets.ModelViewSet):
    queryset = TeacherClassAssignment.objects.all()
    serializer_class = TeacherClassAssignmentSerializer
    permission_classes = [
        IsAuthenticated,
        IsEducationOfficer,
    ]


# --- Teacher Hourly Rate ViewSet ---
class TeacherHourlyRateViewSet(viewsets.ModelViewSet):
    queryset = TeacherHourlyRate.objects.all()
    serializer_class = TeacherHourlyRateSerializer
    permission_classes = [
        IsAuthenticated,
        IsFinanceOfficer,
    ]


# --- Teacher Payroll ViewSet ---
class TeacherPayrollViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = TeacherMonthlyPayrollSerializer

    def get_permissions(self):
        if self.action == "my_payroll":
            return [
                IsAuthenticated(),
                IsTeacher(),
            ]

        if self.action in [
            "calculate",
            "calculate_all",
            "mark_paid",
        ]:
            return [
                IsAuthenticated(),
                IsFinanceOfficer(),
            ]

        return [
            IsAuthenticated(),
            IsFinanceOfficer(),
        ]

    def get_queryset(self):
        user = self.request.user

        if not user or not user.is_authenticated:
            return TeacherMonthlyPayroll.objects.none()

        qs = TeacherMonthlyPayroll.objects.all()

        year = self.request.query_params.get("year")
        month = self.request.query_params.get("month")
        teacher_id = self.request.query_params.get("teacher")

        # Filter by year
        if year:
            try:
                year = int(year)
            except (ValueError, TypeError):
                raise ValidationError("سال باید یک عدد صحیح باشد.")

            qs = qs.filter(year=year)

        # Filter by month
        if month:
            try:
                month = int(month)
            except (ValueError, TypeError):
                raise ValidationError("ماه باید یک عدد صحیح باشد.")

            if not 1 <= month <= 12:
                raise ValidationError("ماه باید بین 1 تا 12 باشد.")

            qs = qs.filter(month=month)

        # Filter by teacher
        if teacher_id:
            try:
                teacher_id = int(teacher_id)
            except (ValueError, TypeError):
                raise ValidationError("شناسه مربی باید یک عدد صحیح باشد.")

            qs = qs.filter(teacher_id=teacher_id)

        role = str(getattr(user, "role", "")).strip().lower()

        # مربی فقط حقوق خودش را می‌بیند
        if role == "teacher":
            teacher = getattr(
                user,
                "teacher_profile",
                None,
            )

            if teacher:
                return qs.filter(teacher=teacher)

            return TeacherMonthlyPayroll.objects.none()

        return qs

    @action(
        detail=False,
        methods=["post"],
    )
    def calculate(self, request):
        teacher_id = request.data.get("teacher")
        year = request.data.get("year")
        month = request.data.get("month")

        if not all([teacher_id, year, month]):
            raise ValidationError("teacher، year و month الزامی هستند.")

        try:
            teacher_id = int(teacher_id)
            year = int(year)
            month = int(month)
        except (ValueError, TypeError):
            raise ValidationError("teacher، year و month باید مقدار معتبر داشته باشند.")

        if not 1 <= month <= 12:
            raise ValidationError("ماه باید بین 1 تا 12 باشد.")

        try:
            teacher = Teacher.objects.get(pk=teacher_id)
        except Teacher.DoesNotExist:
            raise ValidationError("مربی موردنظر یافت نشد.")

        payroll = calculate_teacher_payroll(
            teacher=teacher,
            year=year,
            month=month,
        )

        return Response(
            TeacherMonthlyPayrollSerializer(payroll).data,
            status=status.HTTP_200_OK,
        )

    @action(
        detail=False,
        methods=["post"],
        url_path="calculate-all",
    )
    def calculate_all(self, request):
        year = request.data.get("year")
        month = request.data.get("month")

        if not year or not month:
            raise ValidationError("year و month الزامی هستند.")

        try:
            year = int(year)
            month = int(month)
        except (ValueError, TypeError):
            raise ValidationError("year و month باید مقدار عددی معتبر داشته باشند.")

        if not 1 <= month <= 12:
            raise ValidationError("ماه باید بین 1 تا 12 باشد.")

        teachers = Teacher.objects.all()

        payrolls = []

        for teacher in teachers:
            payroll = calculate_teacher_payroll(
                teacher=teacher,
                year=year,
                month=month,
            )
            payrolls.append(payroll)

        serializer = TeacherMonthlyPayrollSerializer(
            payrolls,
            many=True,
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK,
        )

    @action(
        detail=True,
        methods=["post"],
        url_path="mark-paid"
    )
    def mark_paid(self, request, pk=None):
        payroll = self.get_object()

        payroll.is_paid = True
        payroll.paid_at = timezone.now()

        payroll.save(
            update_fields=[
                "is_paid",
                "paid_at",
            ]
        )

        return Response(
            TeacherMonthlyPayrollSerializer(payroll).data,
            status=status.HTTP_200_OK,
        )

    @action(
        detail=False,
        methods=["get"],
        url_path="my",
    )
    def my_payroll(self, request):
        teacher = getattr(
            request.user,
            "teacher_profile",
            None,
        )

        if not teacher:
            return Response(
                {"detail": "پروفایل مربی یافت نشد."},
                status=status.HTTP_404_NOT_FOUND,
            )

        qs = TeacherMonthlyPayroll.objects.filter(teacher=teacher)

        year = request.query_params.get("year")
        month = request.query_params.get("month")

        if year:
            try:
                year = int(year)
            except (ValueError, TypeError):
                raise ValidationError("سال باید یک عدد صحیح باشد.")

            qs = qs.filter(year=year)

        if month:
            try:
                month = int(month)
            except (ValueError, TypeError):
                raise ValidationError("ماه باید یک عدد صحیح باشد.")

            if not 1 <= month <= 12:
                raise ValidationError("ماه باید بین 1 تا 12 باشد.")

            qs = qs.filter(month=month)

        serializer = self.get_serializer(
            qs,
            many=True,
        )

        return Response(serializer.data)


# --- Dashboard Views ---
@api_view(["GET"])
@permission_classes([IsAuthenticated, IsTeacher])
def teacher_dashboard(request):
    return Response(
        {
            "message": (
                f"خوش آمدید مربی "
                f"{request.user.get_full_name() or request.user.username}"
            ),
            "role": request.user.role,
        },
        status=status.HTTP_200_OK,
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated, IsEducationOfficer])
def education_dashboard(request):
    return Response(
        {
            "message": (
                f"خوش آمدید مسئول آموزش "
                f"{request.user.get_full_name() or request.user.username}"
            ),
            "role": request.user.role,
        },
        status=status.HTTP_200_OK,
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated, IsFinanceOfficer])
def finance_dashboard(request):
    return Response(
        {
            "message": (
                f"خوش آمدید مسئول مالی "
                f"{request.user.get_full_name() or request.user.username}"
            ),
            "role": request.user.role,
        },
        status=status.HTTP_200_OK,
    )


def dashboard_view(request):
    return render(
        request,
        "dashboard.html",
    )
