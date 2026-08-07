from django.urls import path

from . import views
from .views import LoginView

app_name = "users"

urlpatterns = [
    path("login/", LoginView.as_view(), name="login"),
    path("dashboard/teacher/", views.teacher_dashboard, name="teacher-dashboard"),
    path("dashboard/education/", views.education_dashboard, name="education-dashboard"),
]
