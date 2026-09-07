from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from apps.users.models import AcademicTerm, Class, CustomUser, School


class TestClassSessionEndpoints(TestCase):
    def setUp(self):
        self.client = APIClient()

        self.officer = CustomUser.objects.create_user(
            username="officer_test",
            password="Password123!",
            role=CustomUser.Role.EDUCATION_OFFICER,
            is_active=True,
        )

        self.teacher = CustomUser.objects.create_user(
            username="teacher_test",
            password="Password123!",
            role=CustomUser.Role.TEACHER,
            is_active=True,
        )

        self.school = School.objects.create(
            name="مدرسه تست",
            address="آدرس تست",
        )

        self.term = AcademicTerm.objects.create(
            title="ترم پاییز",
            start_date="2026-01-01",
            end_date="2026-12-31",
        )

        self.class_obj = Class.objects.create(
            title="کلاس تست",
            school=self.school,
            academic_term=self.term,
            session_duration=90,
        )

        self.url = reverse("session-list")

    def test_education_officer_can_create_session(self):
        self.client.force_authenticate(user=self.officer)

        response = self.client.post(
            self.url,
            {
                "assigned_class": self.class_obj.id,
                "session_number": 1,
                "held_at": "2026-09-01T10:00:00Z",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        self.assertEqual(
            response.data["assigned_class"],
            self.class_obj.id,
        )

        self.assertEqual(
            response.data["session_number"],
            1,
        )

    def test_teacher_cannot_create_session(self):
        self.client.force_authenticate(user=self.teacher)

        response = self.client.post(
            self.url,
            {
                "assigned_class": self.class_obj.id,
                "session_number": 1,
                "held_at": "2026-09-01T10:00:00Z",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_unauthenticated_user_cannot_access_sessions(self):
        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )