from datetime import date

from rest_framework import status
from rest_framework.test import APITestCase

from apps.users.models import (
    AcademicTerm,
    Class,
    CustomUser,
    School,
    Teacher,
    TeacherClassAssignment,
)


class Phase2APITest(APITestCase):
    def setUp(self):
        self.edu_officer = CustomUser.objects.create_user(
            username="edu_user",
            password="password123",
            role=CustomUser.Role.EDUCATION_OFFICER,
        )
        self.u_teacher1 = CustomUser.objects.create_user(
            username="teacher1", password="password123", role=CustomUser.Role.TEACHER
        )
        self.u_teacher2 = CustomUser.objects.create_user(
            username="teacher2", password="password123", role=CustomUser.Role.TEACHER
        )

        self.teacher1 = Teacher.objects.create(
            user=self.u_teacher1, phone="09121111111"
        )
        self.teacher2 = Teacher.objects.create(
            user=self.u_teacher2, phone="09122222222"
        )

        self.school = School.objects.create(name="مدرسه رازی", address="تهران")
        self.term = AcademicTerm.objects.create(
            title="ترم تابستان ۱۴۰۵",
            term_type=AcademicTerm.TermType.SUMMER,
            start_date=date(2026, 6, 22),
            end_date=date(2026, 9, 22),
        )
        self.sample_class = Class.objects.create(
            title="پایتون پیشرفته",
            school=self.school,
            academic_term=self.term,
            session_duration=Class.DurationChoices.MIN_90,
        )

    def test_class_duration_validation(self):
        self.client.force_authenticate(user=self.edu_officer)
        response = self.client.post(
            "/api/users/classes/",
            {
                "title": "کلاس تست",
                "school": self.school.id,
                "academic_term": self.term.id,
                "session_duration": 45,  
            },
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_overlapping_teacher_assignments_fails(self):
        self.client.force_authenticate(user=self.edu_officer)

        TeacherClassAssignment.objects.create(
            teacher=self.teacher1,
            assigned_class=self.sample_class,
            start_date=date(2026, 6, 22),
            end_date=date(2026, 7, 22),
        )

        response = self.client.post(
            "/api/users/assignments/",
            {
                "teacher": self.teacher2.id,
                "assigned_class": self.sample_class.id,
                "start_date": "2026-07-06",
                "end_date": "2026-08-06",
            },
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_sequential_teacher_assignments_success(self):
        self.client.force_authenticate(user=self.edu_officer)

        TeacherClassAssignment.objects.create(
            teacher=self.teacher1,
            assigned_class=self.sample_class,
            start_date=date(2026, 6, 22),
            end_date=date(2026, 7, 22),
        )

        response = self.client.post(
            "/api/users/assignments/",
            {
                "teacher": self.teacher2.id,
                "assigned_class": self.sample_class.id,
                "start_date": "2026-07-23",
                "end_date": "2026-08-22",
            },
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_teacher_can_only_see_assigned_classes(self):
        TeacherClassAssignment.objects.create(
            teacher=self.teacher1,
            assigned_class=self.sample_class,
            start_date=date(2026, 6, 22),
        )

        self.client.force_authenticate(user=self.u_teacher1)
        res1 = self.client.get("/api/users/classes/")
        self.assertEqual(len(res1.data), 1)

        self.client.force_authenticate(user=self.u_teacher2)
        res2 = self.client.get("/api/users/classes/")
        self.assertEqual(len(res2.data), 0)


    def test_duplicate_school_postal_code(self):
        self.client.force_authenticate(user=self.edu_officer)
        self.client.post(
            "/api/users/schools/",
            {"name": "مدرسه ۱", "address": "آدرس ۱", "postal_code": "1234567890"},
        )

        response = self.client.post(
            "/api/users/schools/",
            {"name": "مدرسه ۲", "address": "آدرس ۲", "postal_code": "1234567890"},
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_assignment_date_outside_term_range(self):
        self.client.force_authenticate(user=self.edu_officer)
        response = self.client.post(
            "/api/users/assignments",
            {
                "teacher": self.techer_profile.id,
                "assigned_class": self.class_obj.id,
                "start_date": "2026-01-01",
                "end_date": "2026-07-01",
            },
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)