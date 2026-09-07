from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

from . import views

app_name = "users"

router = DefaultRouter()
router.register(r"schools", views.SchoolViewSet, basename="school")
router.register(r"terms", views.AcademicTermViewSet, basename="term")
router.register(r"classes", views.ClassViewSet, basename="class")
router.register(
    r"assignments", views.TeacherClassAssignmentViewSet, basename="assignment"
)
router.register(r"teachers", views.TeacherViewSet, basename="teacher")

urlpatterns = [
    path("login/", views.CustomTokenObtainPairView.as_view(), name="login"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token-refresh"),
    path("me/", views.UserMeView.as_view(), name="user-me"),
    path("dashboard/teacher/", views.teacher_dashboard, name="teacher-dashboard"),
    path("dashboard/education/", views.education_dashboard, name="education-dashboard"),
    path("dashboard/finance/", views.finance_dashboard, name="finance-dashboard"),
    path("", include(router.urls)),
]
