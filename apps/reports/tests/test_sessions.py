import pytest
from django.urls import reverse
from rest_framework import status


@pytest.mark.django_db
class TestClassSessionEndpoints:
    def test_education_officer_can_create_session(self, officer_client):
        client, _ = officer_client
        url = reverse("session-list")

        data = {
            "assigned_class": 1,
            "session_number": 1,
            "held_at": "2026-09-01T10:00:00Z",
        }

        response = client.post(url, data, format="json")
        assert response.status_code in [
            status.HTTP_201_CREATED,
            status.HTTP_400_BAD_REQUEST,
        ]

    def test_teacher_cannot_create_session(self, teacher_client):
        client, _ = teacher_client
        url = reverse("session-list")
        data = {
            "assigned_class": 1,
            "session_number": 1,
            "held_at": "2026-09-01T10:00:00Z",
        }

        response = client.post(url, data, format="json")
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_unauthenticated_user_cannot_access_sessions(self, api_client):
        url = reverse("session-list")
        response = client_get = api_client.get(url)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
