from django import forms
from django.contrib import admin
from django.utils.translation import gettext_lazy as _

from .models import Achievement, UserAchievement


class AchievementAdminForm(forms.ModelForm):
    class Meta:
        model = Achievement
        fields = "__all__"

    def clean_criteria_value(self):
        value = self.cleaned_data["criteria_value"]
        if value < 1:
            raise forms.ValidationError(_("Criteria value must be at least 1."))
        return value


@admin.register(Achievement)
class AchievementAdmin(admin.ModelAdmin):
    form = AchievementAdminForm
    list_display = ("name", "code", "tier", "criteria_type", "criteria_value", "xp_reward", "is_active")
    list_filter = ("tier", "criteria_type", "is_active")
    search_fields = ("name", "code", "description")
    prepopulated_fields = {"code": ("name",)}


@admin.register(UserAchievement)
class UserAchievementAdmin(admin.ModelAdmin):
    list_display = ("user", "achievement", "awarded_at")
    list_filter = ("achievement", "awarded_at")
    search_fields = ("user__username", "achievement__name")
    date_hierarchy = "awarded_at"
