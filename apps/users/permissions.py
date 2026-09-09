from rest_framework.permissions import BasePermission


class RolePermission(BasePermission):
    allowed_roles = set()

    def has_permission(self, request, view):
        user = request.user

        if not (user and user.is_authenticated):
            return False

        if user.is_superuser or user.is_staff:
            return True

        role = getattr(user, "role", "")

        if hasattr(role, "value"):
            role = role.value

        return str(role).strip().lower() in self.allowed_roles


class IsTeacher(RolePermission):
    allowed_roles = {
        "teacher",
    }


class IsEducationOfficer(RolePermission):
    allowed_roles = {
        "education_officer",
        "educationofficer",
    }


class IsFinanceOfficer(RolePermission):
    allowed_roles = {
        "finance_officer",
        "financeofficer",
    }


class IsEducationOfficerOrFinanceOfficer(RolePermission):
    allowed_roles = {
        "education_officer",
        "educationofficer",
        "finance_officer",
        "financeofficer",
    }


class IsTeacherOrEducationOfficer(RolePermission):
    allowed_roles = {
        "teacher",
        "education_officer",
        "educationofficer",
    }

    def has_object_permission(self, request, view, obj):
        return self.has_permission(request, view)