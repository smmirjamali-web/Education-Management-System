from rest_framework import permissions


class IsEducationOfficer(permissions.BasePermission):
    """
    Custom permission to only allow education officers to access certain views.
    """

    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False

        if request.user.is_superuser:
            return True

        role = str(getattr(request.user, "role", "")).strip().lower()
        return role == "education_officer"


class IsTeacher(permissions.BasePermission):
    """
    Custom permission to only allow teachers to access certain views.
    """

    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False

        if request.user.is_superuser:
            return True

        role = str(getattr(request.user, "role", "")).strip().lower()
        return role == "teacher"


class IsTeacherOrEducationOfficer(permissions.BasePermission):
    """
    Custom permission to allow teachers and education officers to access certain views.
    """

    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False

        if request.user.is_superuser:
            return True

        role = str(getattr(request.user, "role", "")).strip().lower()
        return role in ["teacher", "education_officer"]
