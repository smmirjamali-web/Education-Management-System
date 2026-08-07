# apps/users/tests/test_commands.py
from io import StringIO

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase

from apps.users.models import CustomUser, School, Teacher


class CreateUserCommandTest(TestCase):
    def setUp(self):
        self.school = School.objects.create(name="Test School")

    def test_create_teacher_user(self):
        out = StringIO()
        call_command(
            "create_user",
            username="teacher1",
            password="testpass123",
            role=CustomUser.Role.TEACHER,
            phone="09120000000",
            emergency_phone="09129999999",
            school_id=self.school.id,
            stdout=out,
        )

        self.assertTrue(CustomUser.objects.filter(username="teacher1").exists())
        teacher = Teacher.objects.get(user__username="teacher1")
        self.assertEqual(teacher.school, self.school)
        self.assertEqual(teacher.phone, "09120000000")
        self.assertEqual(teacher.emergency_phone, "09129999999")

    def test_create_teacher_user_duplicate(self):
        call_command(
            "create_user",
            username="teacher2",
            password="testpass123",
            role=CustomUser.Role.TEACHER,
            phone="09120000000",
            emergency_phone="09129999999",
            school_id=self.school.id,
        )

        out = StringIO()
        call_command(
            "create_user",
            username="teacher2",
            password="testpass123",
            role=CustomUser.Role.TEACHER,
            phone="09120000000",
            emergency_phone="09129999999",
            school_id=self.school.id,
            stdout=out,
        )
        self.assertIn("already exists", out.getvalue())


class SeedDataCommandTest(TestCase):
    def test_seed_data(self):
        out = StringIO()
        call_command("seed_data", stdout=out)

        self.assertTrue(CustomUser.objects.filter(username="teacher").exists())
        self.assertTrue(Teacher.objects.filter(user__username="teacher").exists())
        self.assertTrue(School.objects.filter(name="Sample School").exists())

        teacher = Teacher.objects.get(user__username="teacher")
        self.assertIsNotNone(teacher.school)
        self.assertEqual(teacher.school.name, "Sample School")
