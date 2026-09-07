from rest_framework import permissions


class IsEducationOfficer(permissions.BasePermission):
    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        if getattr(request.user, "is_superuser", False) or getattr(request.user, "is_staff", False):
            return True
        role = getattr(request.user, "role", "")
        if hasattr(role, "value"):
            role = role.value
        role_str = str(role).strip().lower()
        return role_str in ["education_officer", "educationofficer"]

    def has_object_permission(self, request, view, obj):
        return self.has_permission(request, view)


class IsTeacher(permissions.BasePermission):
    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        if getattr(request.user, "is_superuser", False) or getattr(request.user, "is_staff", False):
            return True
        role = getattr(request.user, "role", "")
        if hasattr(role, "value"):
            role = role.value
        return str(role).strip().lower() == "teacher"

    def has_object_permission(self, request, view, obj):
        return self.has_permission(request, view)


class IsTeacherOrEducationOfficer(permissions.BasePermission):
    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        if getattr(request.user, "is_superuser", False) or getattr(request.user, "is_staff", False):
            return True
        role = getattr(request.user, "role", "")
        if hasattr(role, "value"):
            role = role.value
        role_str = str(role).strip().lower()
        return role_str in ["teacher", "education_officer", "educationofficer"]

    def has_object_permission(self, request, view, obj):
        return self.has_permission(request, view)