from django.urls import path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

from apps.users.views import (
    AcademicTermViewSet,
    ClassViewSet,
    CustomTokenObtainPairView,
    SchoolViewSet,
    TeacherClassAssignmentViewSet,
    TeacherHourlyRateViewSet,
    TeacherPayrollViewSet,
    TeacherViewSet,
    UserMeView,
    education_dashboard,
    finance_dashboard,
    teacher_dashboard,
)

app_name = "users"

router = DefaultRouter()
router.register(r"schools", SchoolViewSet, basename="school")
router.register(r"terms", AcademicTermViewSet, basename="academic-term")
router.register(r"classes", ClassViewSet, basename="class")
router.register(r"assignments", TeacherClassAssignmentViewSet, basename="teacher-assignment")
router.register(r"hourly-rates", TeacherHourlyRateViewSet, basename="teacher-hourly-rate")
router.register(r"payrolls", TeacherPayrollViewSet, basename="teacher-payroll")
router.register(r"teachers", TeacherViewSet, basename="teacher")

urlpatterns = [
    path("auth/login/", CustomTokenObtainPairView.as_view(), name="token-obtain"),
    path("auth/refresh/", TokenRefreshView.as_view(), name="token-refresh"),
    path("auth/me/", UserMeView.as_view(), name="user-me"),
    path("dashboard/teacher/", teacher_dashboard, name="teacher-dashboard"),
    path("dashboard/education/", education_dashboard, name="education-dashboard"),
    path("dashboard/finance/", finance_dashboard, name="finance-dashboard"),
] + router.urls