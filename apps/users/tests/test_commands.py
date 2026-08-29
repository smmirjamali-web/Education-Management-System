from io import StringIO

from django.core.management import call_command
from django.test import TestCase

from apps.users.models import CustomUser, School, Teacher


class CreateUserCommandTest(TestCase):
    def test_create_teacher_user(self):
        out = StringIO()
        call_command(
            "create_user",
            username="teacher1",
            password="testpass123",
            role=CustomUser.Role.TEACHER,
            phone="09120000000",
            emergency_phone="09129999999",
            stdout=out,
        )

        self.assertTrue(CustomUser.objects.filter(username="teacher1").exists())
        teacher = Teacher.objects.get(user__username="teacher1")
        self.assertEqual(teacher.phone, "09120000000")
        self.assertEqual(teacher.emergency_phone, "09129999999")

    def test_create_teacher_user_duplicate(self):
        call_command(
            "create_user",
            username="teacher2",
            password="testpass123",
            role=CustomUser.Role.TEACHER,
        )

        out = StringIO()
        call_command(
            "create_user",
            username="teacher2",
            password="testpass123",
            role=CustomUser.Role.TEACHER,
            stdout=out,
        )
        self.assertIn("already exists", out.getvalue())


class SeedDataCommandTest(TestCase):
    def test_seed_data(self):
        out = StringIO()
        call_command("seed_data", stdout=out)

        self.assertTrue(CustomUser.objects.filter(username="teacher_sample").exists())
        self.assertTrue(
            Teacher.objects.filter(user__username="teacher_sample").exists()
        )
        self.assertTrue(School.objects.filter(name="مدرسه نمونه شهید بهشتی").exists())
