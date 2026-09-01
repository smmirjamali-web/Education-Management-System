from rest_framework.permissions import BasePermission


class IsTeacher(BasePermission):
    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        if getattr(request.user, "is_superuser", False) or getattr(request.user, "is_staff", False):
            return True
        role = getattr(request.user, "role", "")
        if hasattr(role, "value"):
            role = role.value
        return str(role).strip().lower() == "teacher"


class IsEducationOfficer(BasePermission):
    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        if getattr(request.user, "is_superuser", False) or getattr(request.user, "is_staff", False):
            return True
        role = getattr(request.user, "role", "")
        if hasattr(role, "value"):
            role = role.value
        return str(role).strip().lower() in ["education_officer", "educationofficer"]


class IsFinanceOfficer(BasePermission):
    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        if getattr(request.user, "is_superuser", False) or getattr(request.user, "is_staff", False):
            return True
        role = getattr(request.user, "role", "")
        if hasattr(role, "value"):
            role = role.value
        return str(role).strip().lower() in ["finance_officer", "financeofficer"]