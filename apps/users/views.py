from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView

from .permissions import IsEducationOfficer, IsFinanceOfficer, IsTeacher
from .serializers import CustomTokenSerializer, UserSerializer


class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenSerializer


class UserMeView(generics.RetrieveUpdateAPIView):


    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user


@api_view(["GET"])
@permission_classes([IsAuthenticated, IsTeacher])
def teacher_dashboard(request):
    return Response(
        {
            "message": f"خوش آمدید مربی {request.user.get_full_name() or request.user.username}",
            "role": request.user.role,
        },
        status=status.HTTP_200_OK,
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated, IsEducationOfficer])
def education_dashboard(request):
    return Response(
        {
            "message": f"خوش آمدید مسئول آموزش {request.user.get_full_name() or request.user.username}",
            "role": request.user.role,
        },
        status=status.HTTP_200_OK,
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated, IsFinanceOfficer])
def finance_dashboard(request):
    return Response(
        {
            "message": f"خوش آمدید مسئول مالی {request.user.get_full_name() or request.user.username}",
            "role": request.user.role,
        },
        status=status.HTTP_200_OK,
    )
