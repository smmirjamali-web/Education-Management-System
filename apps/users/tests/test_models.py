from datetime import date

from django.core.exceptions import ValidationError
from django.test import TestCase

from apps.users.models import (
    AcademicTerm,
    Class,
    CustomUser,
    School,
    Teacher,
    TeacherClassAssignment,
)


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
        teacher = Teacher.objects.create(
            user=self.user,
            phone="09121112233",
            emergency_phone="09129998877",
        )

        self.assertEqual(teacher.user.username, "teacher1")
        self.assertEqual(teacher.phone, "09121112233")
        self.assertEqual(teacher.emergency_phone, "09129998877")


class SchoolModelTest(TestCase):
    def test_create_school(self):
        school = School.objects.create(
            name="Sample School",
            address="Tehran, Iran",
        )

        self.assertEqual(school.name, "Sample School")


class AcademicTermModelTest(TestCase):
    def test_create_term(self):
        term = AcademicTerm.objects.create(
            title="Summer 2026",
            term_type=AcademicTerm.TermType.SUMMER,
            start_date=date(2026, 7, 1),
            end_date=date(2026, 9, 30),
        )

        self.assertEqual(term.title, "Summer 2026")
        self.assertEqual(term.term_type, AcademicTerm.TermType.SUMMER)

    def test_term_date_validation(self):
        term = AcademicTerm(
            title="Invalid Term",
            term_type=AcademicTerm.TermType.REGULAR,
            start_date=date(2026, 9, 30),
            end_date=date(2026, 7, 1),
        )
        with self.assertRaises(ValidationError):
            term.full_clean()


class ClassModelTest(TestCase):
    def setUp(self):
        self.school = School.objects.create(name="Sample School")
        self.user = CustomUser.objects.create_user(
            username="teacher1",
            password="123456",
            role=CustomUser.Role.TEACHER,
        )
        self.teacher = Teacher.objects.create(
            user=self.user,
            phone="09183677009",
            emergency_phone="0987654321",
        )
        self.term = AcademicTerm.objects.create(
            title="Summer 2026",
            term_type=AcademicTerm.TermType.SUMMER,
            start_date=date(2026, 7, 1),
            end_date=date(2026, 9, 30),
        )

    def test_create_class(self):
        classroom = Class.objects.create(
            title="Python Bootcamp",
            school=self.school,
            academic_term=self.term,
            session_duration=Class.DurationChoices.MIN_90,
        )

        self.assertEqual(classroom.title, "Python Bootcamp")
        self.assertEqual(classroom.school, self.school)
        self.assertEqual(classroom.academic_term, self.term)
        self.assertEqual(classroom.session_duration, 90)

    def test_teacher_class_assignment(self):
        classroom = Class.objects.create(
            title="Python Bootcamp",
            school=self.school,
            academic_term=self.term,
            session_duration=Class.DurationChoices.MIN_90,
        )
        assignment = TeacherClassAssignment.objects.create(
            teacher=self.teacher,
            assigned_class=classroom,
            start_date=date(2026, 7, 1),
            end_date=date(2026, 7, 31),
        )

        self.assertEqual(assignment.teacher, self.teacher)
        self.assertEqual(assignment.assigned_class, classroom)
        self.assertEqual(assignment.start_date, date(2026, 7, 1))
