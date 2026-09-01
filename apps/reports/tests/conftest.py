import pytest
from rest_framework.test import APIClient

from apps.users.models import CustomUser


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def create_user(db):
    def make_user(username, role):
        return CustomUser.objects.create_user(
            username=username, password="Password123!", role=role
        )

    return make_user


@pytest.fixture
def officer_client(api_client, create_user):
    officer = create_user("officer_test", "education_officer")
    api_client.force_authenticate(user=officer)
    return api_client, officer


@pytest.fixture
def teacher_client(api_client, create_user):
    teacher = create_user("teacher_test", "teacher")
    api_client.force_authenticate(user=teacher)
    return api_client, teacher
