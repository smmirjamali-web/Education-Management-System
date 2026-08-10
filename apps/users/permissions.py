from rest_framework.permissions import BasePermission


class IsTeacher(BasePermission):
    def has_permission(self, request, view):
        return (
            bool(request.user and request.user.is_authenticated)
            and getattr(request.user, "role", None) == "teacher"
        )


class IsEducationOfficer(BasePermission):
    def has_permission(self, request, view):
        return (
            bool(request.user and request.user.is_authenticated)
            and (
                getattr(request.user, "role", None) == "education_officer"
                or request.user.is_superuser
            )
        )


class IsFinanceOfficer(BasePermission):
    def has_permission(self, request, view):
        return (
            bool(request.user and request.user.is_authenticated)
            and (
                getattr(request.user, "role", None) == "finance_officer"
                or request.user.is_superuser
            )
        )