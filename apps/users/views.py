from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse
from rest_framework_simplejwt.views import TokenObtainPairView

from .models import CustomUser
from .serializers import CustomTokenSerializer


class LoginView(TokenObtainPairView):
    serializer_class = CustomTokenSerializer


@login_required
def teacher_dashboard(request):
    if request.user.role != CustomUser.Role.TEACHER:
        raise PermissionDenied
    return HttpResponse("Teacher Dashboard")


@login_required
def education_dashboard(request):
    if request.user.role != CustomUser.Role.EDUCATION_OFFICER:
        raise PermissionDenied
    return HttpResponse("Education Dashboard")
