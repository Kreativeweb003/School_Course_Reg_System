from django.contrib import admin
from .models import Student, Department, Level


admin.site.register(Level)

@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('name',)