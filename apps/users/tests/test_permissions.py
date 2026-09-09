from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.users.models import CustomUser, Teacher


class PermissionTest(APITestCase):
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

        self.teacher_profile = Teacher.objects.create(
            user=self.teacher,
            phone="09121112233",
            emergency_phone="09129998877",
        )

    def test_unauthenticated_user_access_denied(self):
        response = self.client.get(reverse("users:class-list"))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_teacher_permission(self):
        self.client.force_authenticate(user=self.teacher)

        res_teacher = self.client.get(reverse("users:class-list"))
        self.assertEqual(res_teacher.status_code, status.HTTP_200_OK)

        res_fin = self.client.get(reverse("users:teacher-hourly-rate-list"))
        self.assertEqual(res_fin.status_code, status.HTTP_403_FORBIDDEN)

    def test_education_officer_permission(self):
        self.client.force_authenticate(user=self.education_officer)

        res_edu = self.client.get(reverse("users:class-list"))
        self.assertEqual(res_edu.status_code, status.HTTP_200_OK)

    def test_finance_officer_permission(self):
        self.client.force_authenticate(user=self.finance_officer)

        res_fin = self.client.get(reverse("users:teacher-hourly-rate-list"))
        self.assertEqual(res_fin.status_code, status.HTTP_200_OK)