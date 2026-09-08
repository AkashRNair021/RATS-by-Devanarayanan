from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User, ApplicantProfile


@admin.register(User)
class RATSUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'is_staff')
    list_filter = ('role', 'is_staff', 'is_active')
    fieldsets = UserAdmin.fieldsets + (
        ('RATS Profile', {'fields': ('role', 'phone', 'headline', 'location')}),
    )


@admin.register(ApplicantProfile)
class ApplicantProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'linkedin_url')
    search_fields = ('user__username', 'user__email', 'skills')
