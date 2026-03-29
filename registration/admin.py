from django.contrib import admin
from .models import CourseRegistration
from authentication.models import Student


# ✅ Inline: Shows courses inside each student
class CourseRegistrationInline(admin.TabularInline):
    model = CourseRegistration
    extra = 0
    can_delete = False
    show_change_link = False

    fields = ('course', 'is_registered', 'date_added')
    readonly_fields = ('course', 'is_registered', 'date_added')

    # 🔒 Prevent adding from admin
    def has_add_permission(self, request, obj=None):
        return False

    # 🔒 Prevent deleting
    def has_delete_permission(self, request, obj=None):
        return False

    # ✅ Show only REGISTERED courses
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.filter(is_registered=True)


# ✅ Student Admin (Main Entry Point)
@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('user', 'id')
    search_fields = ('user__username', 'user__email')

    inlines = [CourseRegistrationInline]

    # Optional: make student itself read-only (if you want)
    # def has_add_permission(self, request):
    #     return False

    # def has_delete_permission(self, request, obj=None):
    #     return False