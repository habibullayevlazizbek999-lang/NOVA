"""Persistent records for the personal space-learning experience.

Every model is strictly user-scoped. XP is never stored as a mutable counter on
these records: reward eligibility is guarded by unique constraints and actual
XP is added through :func:`space.services.grant_xp`.
"""
from django.conf import settings
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _


class XpGrant(models.Model):
    """Ledger that makes every non-quiz space reward exactly-once."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="space_xp_grants")
    reason_key = models.CharField(max_length=140)
    amount = models.PositiveIntegerField()
    granted_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-granted_at"]
        indexes = [models.Index(fields=["user", "-granted_at"])]
        constraints = [
            models.UniqueConstraint(fields=["user", "reason_key"], name="unique_space_xp_grant")
        ]

    def __str__(self):
        return _("%(user)s: %(reason)s") % {"user": self.user.username, "reason": self.reason_key}


class LearningEvent(models.Model):
    """A real study action, recorded once per user, topic and local day."""

    class EventType(models.TextChoices):
        BODY = "body", _("Studied celestial body")
        MISSION = "mission", _("Explored mission")
        GALAXY = "galaxy", _("Studied deep-space object")
        ARTICLE = "article", _("Read encyclopedia article")
        TOUR = "tour", _("Completed a tour")
        FACT = "fact", _("Learned a space fact")

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="space_events")
    event_type = models.CharField(max_length=16, choices=EventType.choices)
    entry_key = models.CharField(max_length=80)
    event_date = models.DateField(default=timezone.localdate)
    xp_awarded = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-created_at", "-id"]
        indexes = [
            models.Index(fields=["user", "-created_at"]),
            models.Index(fields=["user", "event_date"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "event_type", "entry_key", "event_date"],
                name="unique_daily_learning_event",
            )
        ]

    def __str__(self):
        return _("%(user)s studied %(entry)s") % {
            "user": self.user.username,
            "entry": self.entry_key,
        }


class TourCompletion(models.Model):
    """A saved guided-tour completion. Replays never grant XP twice."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="space_tours")
    tour_id = models.CharField(max_length=60)
    completed_at = models.DateTimeField(default=timezone.now)
    xp_awarded = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["-completed_at"]
        indexes = [models.Index(fields=["user", "-completed_at"])]
        constraints = [
            models.UniqueConstraint(fields=["user", "tour_id"], name="unique_tour_completion")
        ]

    def __str__(self):
        return _("%(user)s completed %(tour)s") % {
            "user": self.user.username,
            "tour": self.tour_id,
        }


class LibraryItem(models.Model):
    """A bookmark or personal note owned by one user."""

    class ItemType(models.TextChoices):
        PLANET = "planet", _("Favorite planet")
        MISSION = "mission", _("Favorite mission")
        ARTICLE = "article", _("Saved article")
        DISCOVERY = "discovery", _("Saved discovery")
        NOTE = "note", _("Personal note")

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="library_items")
    item_type = models.CharField(max_length=16, choices=ItemType.choices)
    item_key = models.CharField(max_length=120)
    title = models.CharField(max_length=160)
    note = models.TextField(max_length=4000, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        indexes = [
            models.Index(fields=["user", "item_type"]),
            models.Index(fields=["user", "-created_at"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "item_type", "item_key"], name="unique_library_item"
            )
        ]

    def __str__(self):
        return _("%(user)s saved %(title)s") % {
            "user": self.user.username,
            "title": self.title,
        }


class DailyChallengeCompletion(models.Model):
    """One completion per challenge per user per local calendar day."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="daily_challenge_completions")
    challenge_date = models.DateField(default=timezone.localdate)
    challenge_key = models.CharField(max_length=60)
    completed_at = models.DateTimeField(default=timezone.now)
    xp_awarded = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["-completed_at"]
        indexes = [models.Index(fields=["user", "-completed_at"])]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "challenge_date", "challenge_key"],
                name="unique_daily_challenge_completion",
            )
        ]

    def __str__(self):
        return _("%(user)s: %(challenge)s on %(date)s") % {
            "user": self.user.username,
            "challenge": self.challenge_key,
            "date": self.challenge_date.isoformat(),
        }
