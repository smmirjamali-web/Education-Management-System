import django_filters
from django.db.models import Q

from apps.users.models import TeacherClassAssignment

from .models import SessionReport


class SessionReportFilter(django_filters.FilterSet):
    school = django_filters.NumberFilter(
        field_name="session__assigned_class__school_id"
    )

    assigned_class = django_filters.NumberFilter(
        field_name="session__assigned_class_id"
    )

    teacher = django_filters.NumberFilter(
        method="filter_teacher"
    )

    date_after = django_filters.DateFilter(
        field_name="session__held_at",
        lookup_expr="date__gte",
    )

    date_before = django_filters.DateFilter(
        field_name="session__held_at",
        lookup_expr="date__lte",
    )

    class Meta:
        model = SessionReport
        fields = [
            "status",
            "is_late",
            "school",
            "assigned_class",
            "teacher",
            "date_after",
            "date_before",
        ]

    def filter_teacher(self, queryset, name, value):
        assignments = TeacherClassAssignment.objects.filter(
            teacher_id=value
        )

        if not assignments.exists():
            return queryset.none()

        teacher_q = Q()

        for assignment in assignments:
            date_q = Q(
                session__held_at__date__gte=assignment.start_date
            )

            if assignment.end_date:
                date_q &= Q(
                    session__held_at__date__lte=assignment.end_date
                )

            teacher_q |= (
                Q(
                    session__assigned_class_id=assignment.assigned_class_id
                )
                & date_q
            )

        return queryset.filter(teacher_q).distinct()