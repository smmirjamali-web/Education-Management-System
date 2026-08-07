# apps/users/tests/test_permissions.py
from django.test import TestCase
from django.urls import reverse

from apps.users.models import CustomUser, School, Teacher


class PermissionTest(TestCase):
    def setUp(self):
        self.teacher = CustomUser.objects.create_user(
            username="teacher",
            password="testpass123",
            role=CustomUser.Role.TEACHER,
        )
        self.education_officer = CustomUser.objects.create_user(
            username="education",
            password="testpass123",
            role=CustomUser.Role.EDUCATION_OFFICER,
        )
        self.finance_officer = CustomUser.objects.create_user(
            username="finance",
            password="testpass123",
            role=CustomUser.Role.FINANCE_OFFICER,
        )

        self.school = School.objects.create(name="Test School")
        self.teacher_profile = Teacher.objects.create(
            user=self.teacher,
            school=self.school,
            phone="1234567890",
            emergency_phone="0987654321",
        )

    def test_teacher_cannot_access_education_view(self):
        self.client.login(username="teacher", password="testpass123")
        response = self.client.get(reverse("users:education-dashboard"))
        self.assertEqual(response.status_code, 403)

    def test_education_can_access_education_view(self):
        self.client.login(username="education", password="testpass123")
        response = self.client.get(reverse("users:education-dashboard"))
        self.assertEqual(response.status_code, 200)

    def test_finance_cannot_access_teacher_view(self):
        self.client.login(username="finance", password="testpass123")
        response = self.client.get(reverse("users:teacher-dashboard"))
        self.assertEqual(response.status_code, 403)

    def test_teacher_can_access_teacher_view(self):
        self.client.login(username="teacher", password="testpass123")
        response = self.client.get(reverse("users:teacher-dashboard"))
        self.assertEqual(response.status_code, 200)
