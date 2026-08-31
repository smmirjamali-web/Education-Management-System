from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, generics, status, viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView

from .models import (
    AcademicTerm,
    Class,
    School,
    Teacher,
    TeacherClassAssignment,
)
from .permissions import IsEducationOfficer, IsFinanceOfficer, IsTeacher
from .serializers import (
    AcademicTermSerializer,
    ClassSerializer,
    CustomTokenSerializer,
    SchoolSerializer,
    TeacherClassAssignmentSerializer,
    TeacherListSerializer,
    UserSerializer,
)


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


class SchoolViewSet(viewsets.ModelViewSet):
    queryset = School.objects.all()
    serializer_class = SchoolSerializer
    permission_classes = [IsEducationOfficer]


class AcademicTermViewSet(viewsets.ModelViewSet):
    queryset = AcademicTerm.objects.all()
    serializer_class = AcademicTermSerializer
    permission_classes = [IsEducationOfficer]


class ClassViewSet(viewsets.ModelViewSet):
    serializer_class = ClassSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ["school", "academic_term", "assignments__teacher"]
    search_fields = ["title", "school__name"]

    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            return Class.objects.none()

        user_role = str(user.role).lower()

        if user_role == "education_officer" or user.is_superuser:
            return Class.objects.all().distinct()

        elif user_role == "teacher":
            teacher_profile = getattr(user, "teacher_profile", None)
            if not teacher_profile:
                return Class.objects.none()

            candidate_classes = Class.objects.filter(
                assignments__teacher=teacher_profile
            ).distinct()

            valid_class_ids = []
            for cls in candidate_classes:
                latest_assignment = cls.assignments.order_by(
                    "-start_date", "-id"
                ).first()

                if (
                    latest_assignment
                    and latest_assignment.teacher_id == teacher_profile.id
                ):
                    valid_class_ids.append(cls.id)

            return Class.objects.filter(id__in=valid_class_ids)

        return Class.objects.none()

    def get_permissions(self):
        if self.action in ["list", "retrieve"]:
            return [IsAuthenticated()]
        return [IsEducationOfficer()]


class TeacherClassAssignmentViewSet(viewsets.ModelViewSet):
    queryset = TeacherClassAssignment.objects.all()
    serializer_class = TeacherClassAssignmentSerializer
    permission_classes = [IsEducationOfficer]


class TeacherViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Teacher.objects.all()
    serializer_class = TeacherListSerializer
    permission_classes = [IsAuthenticated, IsEducationOfficer]
