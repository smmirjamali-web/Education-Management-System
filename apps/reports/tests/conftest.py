import datetime

import pytest
from rest_framework.test import APIClient

from apps.users.models import (
    AcademicTerm,
    Class,
    CustomUser,
    School,
    Teacher,
    TeacherClassAssignment,
)


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def officer_client(db):
    client = APIClient()
    officer = CustomUser.objects.create_user(
        username="officer_test",
        password="Password123!",
        role=CustomUser.Role.EDUCATION_OFFICER,
        is_active=True,
    )
    client.force_authenticate(user=officer)
    return client, officer


@pytest.fixture
def teacher_client(db):
    client = APIClient()
    user = CustomUser.objects.create_user(
        username="teacher_test",
        password="Password123!",
        role=CustomUser.Role.TEACHER,
        is_active=True,
    )
    teacher_profile = Teacher.objects.create(
        user=user, phone="09123456789", emergency_phone="09123456789"
    )
    client.force_authenticate(user=user)
    return client, user, teacher_profile


@pytest.fixture
def sample_class(db, teacher_client):
    _, _, teacher_profile = teacher_client
    school = School.objects.create(name="مدرسه تست")
    term = AcademicTerm.objects.create(
        title="ترم پاییز",
        start_date=datetime.date(2026, 1, 1),
        end_date=datetime.date(2026, 6, 1),
    )
    cls = Class.objects.create(
        title="کلاس تست",
        school=school,
        academic_term=term,
    )
    TeacherClassAssignment.objects.create(
        teacher=teacher_profile,
        assigned_class=cls,
        start_date=datetime.date(2026, 1, 1),
    )
    return cls
