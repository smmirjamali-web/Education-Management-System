from rest_framework import permissions


class IsEducationOfficer(permissions.BasePermission):
    """
    Custom permission to only allow education officers to access certain views.
    """

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated 
            and str(getattr(request.user, "role", "")).lower() == "education officer"
            )

class IsTeacher(permissions.BasePermission):
    """
    Custom permission to only allow teachers to access certain views.
    """

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated 
            and str(getattr(request.user, "role", "")).lower() == "teacher"
            )

class IsTeacherOrEducationOfficer(permissions.BasePermission):
    """
    Custom permission to allow teachers and education officers to access certain views.
    """

    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        role = str(getattr(request.user, "role", "")).lower()
        return role in ["teacher", "education officer"] or request.user.is_superuser
    