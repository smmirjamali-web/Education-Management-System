from decimal import Decimal

from django.core.exceptions import ValidationError

from apps.reports.models import SessionReport
from apps.users.models import (
    Teacher,
    TeacherHourlyRate,
    TeacherMonthlyPayroll,
)


def calculate_teacher_payroll(
    teacher: Teacher,
    year: int,
    month: int,
) -> TeacherMonthlyPayroll:
    """
    Calculate monthly payroll for a single teacher.

    Only approved and on-time session reports are included.

    Base rate (x) is the 90-minute session rate:
        60 minutes  -> x * 0.7
        90 minutes  -> x
        120 minutes -> x * 1.3

    Summer term:
        session wage * 1.1
    """

    if not isinstance(year, int) or not isinstance(month, int):
        raise ValidationError("سال و ماه باید عدد صحیح باشند.")

    if month < 1 or month > 12:
        raise ValidationError("ماه باید بین 1 تا 12 باشد.")

    reports = (
        SessionReport.objects.filter(
            status=SessionReport.Status.APPROVED,
            is_late=False,
            session__assigned_class__assignments__teacher=teacher,
            session__held_at__year=year,
            session__held_at__month=month,
        )
        .select_related(
            "session__assigned_class__academic_term",
        )
        .distinct()
    )

    counts = {
        60: 0,
        90: 0,
        120: 0,
    }

    gross_amount = Decimal("0")

    # Cache rates so we do not query the database repeatedly
    rate_cache = {}

    for report in reports:
        assigned_class = report.session.assigned_class
        duration = assigned_class.session_duration
        term = assigned_class.academic_term

        if term.id not in rate_cache:
            try:
                rate_cache[term.id] = TeacherHourlyRate.objects.get(
                    teacher=teacher,
                    academic_term=term,
                )
            except TeacherHourlyRate.DoesNotExist:
                raise ValidationError(
                    f"نرخ حق‌التدریس برای {teacher} "
                    f"در ترم «{term.title}» ثبت نشده است."
                )

        rate_obj = rate_cache[term.id]
        x = rate_obj.hourly_rate

        if duration == 60:
            session_wage = x * Decimal("0.7")
        elif duration == 90:
            session_wage = x
        elif duration == 120:
            session_wage = x * Decimal("1.3")
        else:
            raise ValidationError(
                f"مدت زمان جلسه نامعتبر است: {duration}"
            )

        if term.term_type == term.TermType.SUMMER:
            session_wage *= Decimal("1.1")

        counts[duration] += 1
        gross_amount += session_wage

    gross_amount = gross_amount.quantize(Decimal("1"))

    payroll, created = TeacherMonthlyPayroll.objects.get_or_create(
        teacher=teacher,
        year=year,
        month=month,
        defaults={
            "count_60": counts[60],
            "count_90": counts[90],
            "count_120": counts[120],
            "gross_amount": gross_amount,
        },
    )

    if not created:
        if payroll.is_paid:
            raise ValidationError(
                "حقوق این ماه قبلاً پرداخت شده و امکان محاسبه مجدد آن وجود ندارد."
            )

        payroll.count_60 = counts[60]
        payroll.count_90 = counts[90]
        payroll.count_120 = counts[120]
        payroll.gross_amount = gross_amount
        payroll.save(
            update_fields=[
                "count_60",
                "count_90",
                "count_120",
                "gross_amount",
                "calculated_at",
            ]
        )

    return payroll