from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from . import views

app_name = "users"

urlpatterns = [
    path("login/", views.CustomTokenObtainPairView.as_view(), name="login"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token-refresh"),
    
    path("me/", views.UserMeView.as_view(), name="user-me"),
    
    path("dashboard/teacher/", views.teacher_dashboard, name="teacher-dashboard"),
    path("dashboard/education/", views.education_dashboard, name="education-dashboard"),
    path("dashboard/finance/", views.finance_dashboard, name="finance-dashboard"),
]