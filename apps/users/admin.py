from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from apps.users.models import (
    AcademicTerm,
    Class,
    CustomUser,
    School,
    Teacher,
    TeacherClassAssignment,
    TeacherHourlyRate,
    TeacherMonthlyPayroll,
)


class TeacherInline(admin.StackedInline):
    model = Teacher
    can_delete = False
    verbose_name = "پروفایل مربی"
    verbose_name_plural = "پروفایل مربی (شماره تماس و اضطراری)"
    fk_name = "user"
    extra = 0


@admin.register(CustomUser)
class CustomUserAdmin(BaseUserAdmin):
    inlines = (TeacherInline,)
    list_display = ("username", "first_name", "last_name", "role", "is_staff")
    list_filter = ("role", "is_staff", "is_superuser")

    fieldsets = BaseUserAdmin.fieldsets + (
        ("اطلاعات نقش سیستم", {"fields": ("role",)}),
    )

    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ("اطلاعات نقش سیستم", {"fields": ("role",)}),
    )


@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ("get_full_name", "get_username", "phone", "emergency_phone")
    search_fields = ("user__username", "user__first_name", "user__last_name", "phone")

    @admin.display(description="نام و نام خانوادگی")
    def get_full_name(self, obj):
        return obj.user.get_full_name() or obj.user.username

    @admin.display(description="نام کاربری")
    def get_username(self, obj):
        return obj.user.username


@admin.register(School)
class SchoolAdmin(admin.ModelAdmin):
    list_display = ("name", "address")
    search_fields = ("name",)


@admin.register(AcademicTerm)
class AcademicTermAdmin(admin.ModelAdmin):
    list_display = ("title", "term_type", "start_date", "end_date")
    list_filter = ("term_type",)


@admin.register(Class)
class ClassAdmin(admin.ModelAdmin):
    list_display = ("title", "school", "academic_term", "session_duration")
    list_filter = ("school", "academic_term")


@admin.register(TeacherClassAssignment)
class TeacherClassAssignmentAdmin(admin.ModelAdmin):
    list_display = ("teacher", "assigned_class", "start_date", "end_date")
    list_filter = ("assigned_class__school",)


@admin.register(TeacherHourlyRate)
class TeacherHourlyRateAdmin(admin.ModelAdmin):
    list_display = ("teacher", "academic_term", "hourly_rate")
    list_filter = ("academic_term",)
    search_fields = (
        "teacher__user__username",
        "teacher__user__first_name",
        "teacher__user__last_name",
    )


@admin.register(TeacherMonthlyPayroll)
class TeacherMonthlyPayrollAdmin(admin.ModelAdmin):
    list_display = (
        "teacher",
        "year",
        "month",
        "gross_amount",
        "count_60",
        "count_90",
        "count_120",
        "is_paid",
        "calculated_at",
    )
    list_filter = ("year", "month", "is_paid")
    search_fields = (
        "teacher__user__username",
        "teacher__user__first_name",
        "teacher__user__last_name",
    )
    readonly_fields = (
        "count_60",
        "count_90",
        "count_120",
        "gross_amount",
        "calculated_at",
    )