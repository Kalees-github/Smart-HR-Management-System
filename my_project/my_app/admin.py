'''from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Attendance

class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'is_employee', 'is_staff', 'is_superuser')
    list_filter = ('is_employee', 'is_staff', 'is_superuser')

    fieldsets = UserAdmin.fieldsets + (
        ('Role', {'fields': ('is_employee',)}),
    )

admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(Attendance)'''


from django.contrib import admin
from .models import  Attendance


admin.site.register(Attendance)
