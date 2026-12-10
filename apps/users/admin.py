# apps/users/admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import CustomUser, PasswordResetRequest

class CustomUserAdmin(UserAdmin):
    model = CustomUser
    list_display = ['username', 'email', 'role', 'is_active', 'is_staff']
    list_filter = ['role', 'is_active', 'is_staff']
    search_fields = ['username', 'email', 'first_name', 'last_name']
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Información Adicional', {'fields': ('role', 'phone')}),
    )
    fieldsets = UserAdmin.fieldsets + (
        ('Información Adicional', {'fields': ('role', 'phone')}),
    )

admin.site.register(CustomUser, CustomUserAdmin)


@admin.register(PasswordResetRequest)
class PasswordResetRequestAdmin(admin.ModelAdmin):
    list_display = ['identifier', 'requested_user', 'status', 'requested_at', 'resolved_by']
    list_filter = ['status', 'requested_at']
    search_fields = ['identifier', 'requested_user__username']
    readonly_fields = ['identifier', 'requested_user', 'requested_at', 'resolved_by', 'resolved_at']