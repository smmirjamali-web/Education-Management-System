from datetime import date

from django.test import TestCase

from apps.users.models import AcademicTerm, Class, CustomUser, School, Teacher


class UserModelTest(TestCase):
    def test_create_teacher_user(self):
        user = CustomUser.objects.create_user(
            username="teacher1",
            password="123456",
            role=CustomUser.Role.TEACHER,
        )

        self.assertEqual(user.username, "teacher1")
        self.assertEqual(user.role, CustomUser.Role.TEACHER)
        self.assertTrue(user.check_password("123456"))


class TeacherModelTest(TestCase):
    def setUp(self):
        self.user = CustomUser.objects.create_user(
            username="teacher1",
            password="123456",
            role=CustomUser.Role.TEACHER,
        )

    def test_create_teacher(self):
        self.school = School.objects.create(
            name="Sample School",
        )
        teacher = Teacher.objects.create(
            user=self.user,
            school=self.school,
            phone="1234567890",
            emergency_phone="0987654321",
        )

        self.assertEqual(teacher.user.username, "teacher1")
        self.assertEqual(teacher.phone, "1234567890")
        self.assertEqual(teacher.emergency_phone, "0987654321")
        self.assertEqual(teacher.school, self.school)


class SchoolModelTest(TestCase):
    def test_create_school(self):
        school = School.objects.create(
            name="Sample School",
        )

        self.assertEqual(school.name, "Sample School")


class AcademicTermModelTest(TestCase):
    def test_create_term(self):
        term = AcademicTerm.objects.create(
            title="Summer 2026",
            start_date=date(2026, 7, 1),
            end_date=date(2026, 9, 30),
        )

        self.assertEqual(term.title, "Summer 2026")


class ClassModelTest(TestCase):
    def setUp(self):

        self.school = School.objects.create(
            name="Sample School",
        )

        self.user = CustomUser.objects.create_user(
            username="teacher1",
            password="123456",
            role=CustomUser.Role.TEACHER,
        )

        self.teacher = Teacher.objects.create(
            user=self.user,
            school=self.school,
            phone="09183677009",
            emergency_phone="0987654321",
        )

        self.term = AcademicTerm.objects.create(
            title="Summer 2026",
            start_date=date(2026, 7, 1),
            end_date=date(2026, 9, 30),
        )

    def test_create_class(self):

        classroom = Class.objects.create(
            title="Python",
            school=self.school,
            academic_term=self.term,
            teacher=self.teacher,
        )

        self.assertEqual(classroom.teacher, self.teacher)
        self.assertEqual(classroom.school, self.school)
        self.assertEqual(classroom.academic_term, self.term)
