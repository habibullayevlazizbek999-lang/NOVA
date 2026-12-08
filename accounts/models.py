"""User, profile and activity models."""
import math

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models import F
from django.utils import timezone
from django.utils.translation import gettext_lazy as _


class User(AbstractUser):
    """Extended user: Django auth plus NOVA role."""

    class Role(models.TextChoices):
        MEMBER = "member", _("Member")
        CREATOR = "creator", _("Creator")
        ADMIN = "admin", _("Administrator")

    email = models.EmailField(_("email address"), unique=True)
    role = models.CharField(max_length=16, choices=Role.choices, default=Role.MEMBER)

    class Meta:
        ordering = ["username"]

    def __str__(self):
        return f"{self.username} ({self.role})"

    def save(self, *args, **kwargs):
        self.email = self.email.strip().lower()
        self.username = self.username.lower()
        super().save(*args, **kwargs)


class Profile(models.Model):
    """Public-facing profile and gamification state for a user."""

    XP_PER_LEVEL = 250

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)
    headline = models.CharField(max_length=120, blank=True, default=_("Explorer at NOVA"))
    bio = models.TextField(max_length=600, blank=True)
    location = models.CharField(max_length=80, blank=True)
    website = models.URLField(max_length=200, blank=True)
    xp = models.PositiveIntegerField(default=0)
    streak = models.PositiveIntegerField(default=0)
    longest_streak = models.PositiveIntegerField(default=0)
    last_active_date = models.DateField(blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-xp", "user__username"]
        indexes = [models.Index(fields=["-xp"])]

    def __str__(self):
        return _("Profile of %(username)s") % {"username": self.user.username}

    @property
    def display_name(self):
        return self.user.get_full_name() or self.user.username

    @property
    def initials(self):
        source = self.display_name.strip()
        parts = source.split()
        if len(parts) > 1:
            return (parts[0][0] + parts[-1][0]).upper()
        return source[:2].upper() or "NV"

    @property
    def level(self):
        return int(math.floor(self.xp / self.XP_PER_LEVEL)) + 1

    @property
    def xp_in_level(self):
        return self.xp % self.XP_PER_LEVEL

    @property
    def xp_to_next_level(self):
        return self.XP_PER_LEVEL - self.xp_in_level

    @property
    def level_progress(self):
        return round((self.xp_in_level / self.XP_PER_LEVEL) * 100)

    def add_xp(self, amount):
        """Award XP atomically and return the new total."""
        amount = max(0, int(amount))
        if not amount:
            return self.xp
        type(self).objects.filter(pk=self.pk).update(
            xp=F("xp") + amount, updated_at=timezone.now()
        )
        self.refresh_from_db(fields=["xp", "updated_at"])
        return self.xp

    def register_activity(self):
        """Maintain the daily login streak; safe to call repeatedly."""
        today = timezone.localdate()
        if self.last_active_date == today:
            return False
        if self.last_active_date and (today - self.last_active_date).days == 1:
            self.streak += 1
        else:
            self.streak = 1
        self.longest_streak = max(self.longest_streak, self.streak)
        self.last_active_date = today
        self.save(update_fields=["streak", "longest_streak", "last_active_date", "updated_at"])
        return True


class ActivityType(models.TextChoices):
    LOGIN = "login", _("Signed in")
    PROJECT = "project", _("Project")
    AI = "ai", _("AI Studio")
    ACHIEVEMENT = "achievement", _("Achievement")
    PROFILE = "profile", _("Profile")
    WORLD = "world", _("3D World")


class UserActivity(models.Model):
    """Chronological audit of meaningful user actions."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="activities")
    activity_type = models.CharField(max_length=20, choices=ActivityType.choices, default=ActivityType.LOGIN)
    title = models.CharField(max_length=160)
    description = models.CharField(max_length=300, blank=True)
    url = models.CharField(max_length=300, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = _("User activities")
        indexes = [models.Index(fields=["user", "-created_at"])]

    def __str__(self):
        return _("%(username)s: %(title)s") % {"username": self.user.username, "title": self.title}

    @property
    def icon(self):
        return {
            ActivityType.LOGIN: "sparkle",
            ActivityType.PROJECT: "cube",
            ActivityType.AI: "chat",
            ActivityType.ACHIEVEMENT: "trophy",
            ActivityType.PROFILE: "user",
            ActivityType.WORLD: "globe",
        }.get(self.activity_type, "sparkle")


def log_activity(user, activity_type, title, description="", url="", **metadata):
    """Small helper so views never duplicate activity-creation logic."""
    if not user or not user.is_authenticated:
        return None
    return UserActivity.objects.create(
        user=user,
        activity_type=activity_type,
        title=str(title)[:160],
        description=str(description)[:300],
        url=url,
        metadata=metadata,
    )
