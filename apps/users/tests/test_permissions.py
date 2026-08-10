from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.users.models import CustomUser, Teacher


class PermissionTest(APITestCase):
    def setUp(self):
        # ایجاد کاربران با نقش‌های سه‌گانه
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

        # ساخت پروفایل مربی (بدون وابستگی مستقیم به مدرسه)
        self.teacher_profile = Teacher.objects.create(
            user=self.teacher,
            phone="09121112233",
            emergency_phone="09129998877",
        )

    def test_unauthenticated_user_access_denied(self):
        """کاربر لاگین‌نشده نباید به داشبوردها دسترسی داشته باشد"""
        response = self.client.get(reverse("users:teacher-dashboard"))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_teacher_permission(self):
        """مربی فقط به بخش مربی دسترسی دارد و نه مسئول آموزش یا مالی"""
        self.client.force_authenticate(user=self.teacher)

        # دسترسی به داشبورد مربی -> مجاز
        res_teacher = self.client.get(reverse("users:teacher-dashboard"))
        self.assertEqual(res_teacher.status_code, status.HTTP_200_OK)

        # دسترسی به داشبورد آموزش -> غیرمجاز
        res_edu = self.client.get(reverse("users:education-dashboard"))
        self.assertEqual(res_edu.status_code, status.HTTP_403_FORBIDDEN)

        # دسترسی به داشبورد مالی -> غیرمجاز
        res_fin = self.client.get(reverse("users:finance-dashboard"))
        self.assertEqual(res_fin.status_code, status.HTTP_403_FORBIDDEN)

    def test_education_officer_permission(self):
        """مسئول آموزش فقط به بخش آموزش دسترسی دارد"""
        self.client.force_authenticate(user=self.education_officer)

        res_edu = self.client.get(reverse("users:education-dashboard"))
        self.assertEqual(res_edu.status_code, status.HTTP_200_OK)

        res_teacher = self.client.get(reverse("users:teacher-dashboard"))
        self.assertEqual(res_teacher.status_code, status.HTTP_403_FORBIDDEN)

    def test_finance_officer_permission(self):
        """مسئول مالی فقط به بخش مالی دسترسی دارد"""
        self.client.force_authenticate(user=self.finance_officer)

        res_fin = self.client.get(reverse("users:finance-dashboard"))
        self.assertEqual(res_fin.status_code, status.HTTP_200_OK)

        res_teacher = self.client.get(reverse("users:teacher-dashboard"))
        self.assertEqual(res_teacher.status_code, status.HTTP_403_FORBIDDEN)

    def test_user_me_endpoint(self):
        """تست اندپوینت /api/users/me/ برای دریافت نقش و مشخصات کاربر جاری"""
        self.client.force_authenticate(user=self.teacher)
        response = self.client.get(reverse("users:user-me"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["username"], "teacher")
        self.assertEqual(response.data["role"], CustomUser.Role.TEACHER)
        self.assertIn("teacher_profile", response.data)
