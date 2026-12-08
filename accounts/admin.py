from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import ActivityType, Profile, User, UserActivity


class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    extra = 0
    fields = ("headline", "bio", "location", "website", "xp", "streak", "longest_streak")


@admin.register(User)
class NovaUserAdmin(UserAdmin):
    inlines = (ProfileInline,)
    list_display = ("username", "email", "role", "is_staff", "is_active", "date_joined")
    list_filter = ("role", "is_staff", "is_active", "groups")
    fieldsets = UserAdmin.fieldsets + (("NOVA", {"fields": ("role",)}),)
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("NOVA", {"fields": ("email", "role")}),
    )
    search_fields = ("username", "email", "first_name", "last_name")


@admin.register(UserActivity)
class UserActivityAdmin(admin.ModelAdmin):
    list_display = ("user", "activity_type", "title", "created_at")
    list_filter = ("activity_type", "created_at")
    search_fields = ("title", "description", "user__username")
    date_hierarchy = "created_at"
