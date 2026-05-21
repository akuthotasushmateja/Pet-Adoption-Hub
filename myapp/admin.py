from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser

class CustomUserAdmin(UserAdmin):
    list_display = ('email', 'phone', 'role', 'seller_id', 'is_verified', 'is_active', 'is_staff', 'is_superuser')
    list_filter = ('role', 'is_verified', 'is_active', 'is_staff', 'is_superuser')
    list_editable = ('is_verified',)

    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal Info', {'fields': ('phone',)}),
        ('Permissions', {
            'fields': ('role', 'seller_id', 'is_verified', 'is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')
        }),
        ('Important Dates', {'fields': ('last_login', 'date_joined')}),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'phone', 'password1', 'password2', 'role', 'seller_id', 'is_verified', 'is_active', 'is_staff', 'is_superuser')
        }),
    )

    search_fields = ('email', 'phone', 'role')
    ordering = ('email',)
    filter_horizontal = ('groups', 'user_permissions')

    def has_module_permission(self, request):
        return request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser
    

admin.site.register(CustomUser, CustomUserAdmin)
