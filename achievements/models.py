"""Achievement definitions and awards."""
from django.db import IntegrityError, models, transaction
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from accounts.models import ActivityType, Profile, User, log_activity

from .localization import translated_description, translated_name


class Achievement(models.Model):
    class Tier(models.TextChoices):
        BRONZE = "bronze", _("Bronze")
        SILVER = "silver", _("Silver")
        GOLD = "gold", _("Gold")
        PLATINUM = "platinum", _("Platinum")

    class Criteria(models.TextChoices):
        PROJECTS = "projects", _("Published projects")
        CONVERSATIONS = "conversations", _("AI conversations")
        MESSAGES = "messages", _("AI messages")
        ACHIEVEMENTS = "achievements", _("Badges earned")
        STREAK = "streak", _("Daily streak")
        XP = "xp", _("Total XP")
        QUIZ = "quiz", _("Space quiz mastery")
        DISCOVERY = "space_discovery", _("Bodies studied")
        MISSIONS = "space_missions", _("Missions explored")
        TOURS = "space_tours", _("Guided tours completed")
        GALAXY = "space_galaxy", _("Deep-space objects studied")
        CHALLENGES = "space_challenges", _("Daily challenges completed")
        LIBRARY = "space_library", _("Library items saved")
        MASTERY = "space_mastery", _("Space learning mastery")
        ENGLISH_LESSONS = "english_lessons", _("English lessons completed")
        ENGLISH_GRAMMAR = "english_grammar", _("English grammar lessons completed")
        ENGLISH_VOCAB = "english_vocab", _("English words learned")
        ENGLISH_READING = "english_reading", _("English reading lessons completed")
        ENGLISH_WRITING = "english_writing", _("English writing reflections")
        ENGLISH_GRADUATE = "english_graduate", _("English lessons completed for graduation")

    code = models.SlugField(max_length=60, unique=True)
    name = models.CharField(max_length=100)
    description = models.CharField(max_length=240)
    icon = models.CharField(max_length=40, default="trophy")
    tier = models.CharField(max_length=12, choices=Tier.choices, default=Tier.BRONZE)
    criteria_type = models.CharField(max_length=20, choices=Criteria.choices, default=Criteria.XP)
    criteria_value = models.PositiveIntegerField(default=100)
    xp_reward = models.PositiveIntegerField(default=50)
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "name"]
        indexes = [
            models.Index(fields=["is_active", "sort_order", "name"]),
            models.Index(fields=["is_active", "criteria_value"]),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(criteria_value__gte=1),
                name="achievement_criteria_value_positive",
            )
        ]

    def __str__(self):
        return _("%(name)s (%(tier)s)") % {"name": self.name, "tier": self.tier}

    @property
    def display_name(self):
        """Full title in the active language, never an internal code."""
        return translated_name(self)

    @property
    def display_description(self):
        """Full description in the active language."""
        return translated_description(self)


class UserAchievement(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="user_achievements")
    achievement = models.ForeignKey(Achievement, on_delete=models.CASCADE, related_name="holders")
    awarded_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-awarded_at"]
        indexes = [models.Index(fields=["user", "-awarded_at"])]
        constraints = [
            models.UniqueConstraint(fields=["user", "achievement"], name="unique_user_achievement")
        ]

    def __str__(self):
        return _("%(username)s earned %(name)s") % {
            "username": self.user.username,
            "name": self.achievement.name,
        }

    @classmethod
    def award(cls, user, achievement):
        """Award a badge exactly once; returns the award or None.

        The award, XP grant and activity entry are one atomic unit. A unique
        constraint plus IntegrityError handling keeps concurrent evaluations
        from granting the same badge twice.
        """
        try:
            with transaction.atomic():
                award = cls.objects.create(user=user, achievement=achievement)
                profile, _created = Profile.objects.get_or_create(user=user)
                profile.add_xp(achievement.xp_reward)
                log_activity(
                    user,
                    ActivityType.ACHIEVEMENT,
                    _("Badge unlocked: %(name)s") % {"name": achievement.name},
                    achievement.description,
                    reverse("achievements:leaderboard"),
                )
        except IntegrityError:
            return None

        # Keep the per-request reverse cache coherent for chained evaluations
        # and for templates rendered immediately after an award.
        if hasattr(user, "profile"):
            user.profile.refresh_from_db()
        return award


class QuizAttempt(models.Model):
    """A server-validated Solar System quiz result.

    ``client_id`` makes repeated submissions idempotent, so a retry after a
    network failure cannot create a second result or grant XP twice.
    """

    class Difficulty(models.TextChoices):
        BEGINNER = "beginner", _("Beginner")
        INTERMEDIATE = "intermediate", _("Intermediate")
        ADVANCED = "advanced", _("Advanced")

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="quiz_attempts")
    client_id = models.CharField(max_length=80)
    difficulty = models.CharField(max_length=16, choices=Difficulty.choices)
    score = models.PositiveSmallIntegerField()
    correct_answers = models.PositiveSmallIntegerField()
    total_questions = models.PositiveSmallIntegerField()
    duration_seconds = models.PositiveIntegerField(default=0)
    answers = models.JSONField(default=list, blank=True)
    xp_awarded = models.PositiveIntegerField(default=0)
    completed_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-completed_at", "-id"]
        indexes = [
            models.Index(fields=["user", "-completed_at"]),
            models.Index(fields=["user", "score"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "client_id"], name="unique_quiz_attempt_client"
            ),
            models.CheckConstraint(
                condition=models.Q(total_questions__gte=1),
                name="quiz_attempt_has_questions",
            ),
        ]

    def __str__(self):
        return _("%(username)s scored %(score)s on %(difficulty)s") % {
            "username": self.user.username,
            "score": self.score,
            "difficulty": self.get_difficulty_display(),
        }


def achievement_counters(user):
    """Single source of truth for criteria values, read fresh from the DB."""
    from core.world_content import BODY_IDS, GALAXY_IDS, MISSION_IDS, PLANET_IDS

    from english import content as english_content
    from english.models import (
        LessonCompletion as EnglishLessonCompletion,
        ReflectionSubmission as EnglishReflectionSubmission,
        VocabularyProgress as EnglishVocabularyProgress,
    )
    from space.models import DailyChallengeCompletion, LearningEvent, LibraryItem, TourCompletion

    profile, _created = Profile.objects.get_or_create(user=user)
    events = LearningEvent.objects.filter(user=user)
    quiz_difficulties = (
        user.quiz_attempts.filter(score__gte=80).values("difficulty").distinct().count()
    )
    studied_planets = events.filter(
        event_type=LearningEvent.EventType.BODY, entry_key__in=PLANET_IDS
    ).values("entry_key").distinct().count()
    studied_missions = events.filter(
        event_type=LearningEvent.EventType.MISSION, entry_key__in=MISSION_IDS
    ).values("entry_key").distinct().count()
    studied_galaxy = events.filter(
        event_type=LearningEvent.EventType.GALAXY, entry_key__in=GALAXY_IDS
    ).values("entry_key").distinct().count()
    completed_tours = TourCompletion.objects.filter(user=user).count()
    mastery_pillars = sum(
        1
        for ready in (
            studied_planets >= len(PLANET_IDS),
            studied_missions >= 5,
            completed_tours >= 3,
            studied_galaxy >= 5,
        )
        if ready
    )
    english_done = set(
        EnglishLessonCompletion.objects.filter(user=user).values_list("lesson_id", flat=True)
    )
    english_grammar_ids = {
        lesson["id"] for lesson in english_content.LESSONS if lesson["skill"] == "grammar"
    }
    english_reading_ids = {
        lesson["id"] for lesson in english_content.LESSONS if lesson["skill"] == "reading"
    }
    english_lessons_done = len(english_done)
    return {
        Achievement.Criteria.PROJECTS: user.projects.filter(status="published").count(),
        Achievement.Criteria.CONVERSATIONS: user.conversations.count(),
        Achievement.Criteria.MESSAGES: user.messages.count(),
        Achievement.Criteria.ACHIEVEMENTS: user.user_achievements.count(),
        Achievement.Criteria.STREAK: profile.streak,
        Achievement.Criteria.XP: profile.xp,
        Achievement.Criteria.QUIZ: quiz_difficulties,
        Achievement.Criteria.DISCOVERY: events.filter(
            event_type=LearningEvent.EventType.BODY, entry_key__in=BODY_IDS
        ).values("entry_key").distinct().count(),
        Achievement.Criteria.MISSIONS: studied_missions,
        Achievement.Criteria.TOURS: completed_tours,
        Achievement.Criteria.GALAXY: studied_galaxy,
        Achievement.Criteria.CHALLENGES: DailyChallengeCompletion.objects.filter(user=user).count(),
        Achievement.Criteria.LIBRARY: LibraryItem.objects.filter(user=user).count(),
        Achievement.Criteria.MASTERY: mastery_pillars,
        Achievement.Criteria.ENGLISH_LESSONS: english_lessons_done,
        Achievement.Criteria.ENGLISH_GRAMMAR: len(english_done & english_grammar_ids),
        Achievement.Criteria.ENGLISH_VOCAB: EnglishVocabularyProgress.objects.filter(
            user=user, status=EnglishVocabularyProgress.Status.LEARNED
        ).count(),
        Achievement.Criteria.ENGLISH_READING: len(english_done & english_reading_ids),
        Achievement.Criteria.ENGLISH_WRITING: EnglishReflectionSubmission.objects.filter(
            user=user, kind=EnglishReflectionSubmission.Kind.WRITING
        ).count(),
        Achievement.Criteria.ENGLISH_GRADUATE: english_lessons_done,
    }
