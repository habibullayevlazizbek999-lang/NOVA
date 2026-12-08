"""User-specific progress for the NOVA English Academy.

Curriculum content is intentionally static (see ``english.content``). These
models store only data that belongs to a learner: completions, attempts,
vocabulary scheduling, daily task state and open-ended self-assessments.
Every reward is guarded with the existing ``space.XpGrant`` ledger.
"""
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from accounts.models import User


class LessonCompletion(models.Model):
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="english_lesson_completions"
    )
    lesson_id = models.CharField(max_length=100)
    course_id = models.CharField(max_length=100)
    level = models.CharField(max_length=2)
    xp_awarded = models.PositiveIntegerField(default=0)
    completed_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-completed_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "lesson_id"], name="unique_english_lesson_completion"
            )
        ]
        indexes = [models.Index(fields=["user", "level"])]

    def __str__(self):
        return f"{self.user.username}: {self.lesson_id}"


class ExerciseAttempt(models.Model):
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="english_exercise_attempts"
    )
    exercise_id = models.CharField(max_length=120)
    lesson_id = models.CharField(max_length=100, blank=True)
    client_id = models.CharField(max_length=120, blank=True, default="")
    submitted = models.JSONField(default=dict)
    is_correct = models.BooleanField(default=False)
    score = models.PositiveIntegerField(default=0)
    feedback = models.TextField(blank=True)
    awarded_xp = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "exercise_id", "client_id"],
                condition=~models.Q(client_id=""),
                name="unique_english_attempt_client",
            )
        ]
        indexes = [
            models.Index(fields=["user", "exercise_id"]),
            models.Index(fields=["user", "is_correct"]),
        ]

    def __str__(self):
        return f"{self.user.username}: {self.exercise_id}"


class VocabularyProgress(models.Model):
    class Status(models.TextChoices):
        LEARNING = "learning", _("Learning")
        LEARNED = "learned", _("Learned")
        DIFFICULT = "difficult", _("Difficult")

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="english_vocabulary"
    )
    word_id = models.CharField(max_length=100)
    status = models.CharField(
        max_length=12, choices=Status.choices, default=Status.LEARNING
    )
    review_count = models.PositiveIntegerField(default=0)
    correct_count = models.PositiveIntegerField(default=0)
    incorrect_count = models.PositiveIntegerField(default=0)
    server_review_count = models.PositiveIntegerField(default=0)
    server_correct_count = models.PositiveIntegerField(default=0)
    ease_factor = models.DecimalField(max_digits=4, decimal_places=2, default=2.50)
    interval_days = models.PositiveIntegerField(default=0)
    due_date = models.DateField(default=timezone.localdate)
    first_seen_at = models.DateTimeField(default=timezone.now)
    last_reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["due_date", "word_id"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "word_id"], name="unique_english_vocab_progress"
            )
        ]
        indexes = [models.Index(fields=["user", "status"])]

    def __str__(self):
        return f"{self.user.username}: {self.word_id} ({self.status})"


class DailyTaskCompletion(models.Model):
    class Verification(models.TextChoices):
        SERVER = "server", _("Server checked")
        SELF = "self", _("Self reported")

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="english_daily_completions"
    )
    day = models.DateField(default=timezone.localdate)
    task_key = models.CharField(max_length=180)
    task_type = models.CharField(max_length=24)
    target_id = models.CharField(max_length=120)
    correct = models.BooleanField(default=False)
    score = models.PositiveIntegerField(default=0)
    max_score = models.PositiveIntegerField(default=0)
    verification = models.CharField(
        max_length=10,
        choices=Verification.choices,
        default=Verification.SERVER,
    )
    xp_awarded = models.PositiveIntegerField(default=0)
    completed_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-day", "task_key"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "day", "task_key"], name="unique_english_daily_task"
            )
        ]
        indexes = [models.Index(fields=["user", "day"])]

    def __str__(self):
        return f"{self.user.username}: {self.day} {self.task_key}"


class ReflectionSubmission(models.Model):
    """Open-ended writing/speaking work with explicit self-assessment only."""

    class Kind(models.TextChoices):
        WRITING = "writing", _("Writing")
        SPEAKING = "speaking", _("Speaking")

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="english_reflections"
    )
    kind = models.CharField(max_length=10, choices=Kind.choices)
    prompt_id = models.CharField(max_length=100)
    level = models.CharField(max_length=2)
    self_score = models.PositiveSmallIntegerField(default=3)
    checklist = models.JSONField(default=list)
    reflection = models.TextField(blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "kind", "prompt_id"],
                name="unique_english_reflection_prompt",
            )
        ]
        indexes = [models.Index(fields=["user", "kind"])]

    def __str__(self):
        return f"{self.user.username}: {self.kind} {self.prompt_id}"


class GrammarMastery(models.Model):
    """Server-owned mastery state for one grammar topic."""

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="english_grammar_mastery"
    )
    topic_id = models.CharField(max_length=120)
    level = models.CharField(max_length=2)
    correct_attempts = models.PositiveIntegerField(default=0)
    total_attempts = models.PositiveIntegerField(default=0)
    mastery_score = models.PositiveIntegerField(default=0)
    mastered = models.BooleanField(default=False)
    last_practiced_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["level", "topic_id"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "topic_id"], name="unique_english_grammar_mastery"
            )
        ]
        indexes = [models.Index(fields=["user", "mastered"])]

    def __str__(self):
        return f"{self.user.username}: {self.topic_id} ({self.mastery_score}%)"


class PlacementSession(models.Model):
    """Adaptive placement progress. Difficulty and scoring stay server-side."""

    class Status(models.TextChoices):
        IN_PROGRESS = "in_progress", _("In progress")
        COMPLETED = "completed", _("Completed")

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="english_placement_sessions"
    )
    client_id = models.CharField(max_length=120, blank=True, default="")
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.IN_PROGRESS
    )
    current_difficulty = models.PositiveSmallIntegerField(default=2)
    answered_count = models.PositiveIntegerField(default=0)
    correct_count = models.PositiveIntegerField(default=0)
    skill_scores = models.JSONField(default=dict)
    used_question_ids = models.JSONField(default=list)
    estimated_level = models.CharField(max_length=2, blank=True)
    score = models.PositiveIntegerField(default=0)
    max_score = models.PositiveIntegerField(default=0)
    started_at = models.DateTimeField(default=timezone.now)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-started_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "client_id"],
                condition=~models.Q(client_id=""),
                name="unique_english_placement_client",
            )
        ]

    def __str__(self):
        return f"{self.user.username}: placement {self.pk} ({self.status})"


class MistakeEntry(models.Model):
    """One incorrect objective answer, with server-captured correction data."""

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="english_mistakes"
    )
    exercise_id = models.CharField(max_length=120)
    lesson_id = models.CharField(max_length=100, blank=True)
    topic_id = models.CharField(max_length=120, blank=True)
    skill = models.CharField(max_length=24, blank=True)
    question = models.TextField(blank=True)
    correct_answer = models.JSONField(default=dict)
    explanation_uz = models.TextField(blank=True)
    retry_count = models.PositiveIntegerField(default=0)
    correct_retry_count = models.PositiveIntegerField(default=0)
    resolved = models.BooleanField(default=False)
    first_seen_at = models.DateTimeField(default=timezone.now)
    last_seen_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["resolved", "-last_seen_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "exercise_id"], name="unique_english_mistake"
            )
        ]
        indexes = [models.Index(fields=["user", "resolved"])]

    def __str__(self):
        return f"{self.user.username}: mistake {self.exercise_id}"


class MistakeEvent(models.Model):
    """Retry history for a single mistake entry."""

    mistake = models.ForeignKey(
        MistakeEntry, on_delete=models.CASCADE, related_name="events"
    )
    is_correct = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.mistake.exercise_id}: {'correct' if self.is_correct else 'retry'}"


class MockAttempt(models.Model):
    """Authoritative, server-graded mock test result."""

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="english_mock_attempts"
    )
    mock_id = models.CharField(max_length=100)
    client_id = models.CharField(max_length=120, blank=True, default="")
    score = models.PositiveIntegerField(default=0)
    max_score = models.PositiveIntegerField(default=0)
    correct_count = models.PositiveIntegerField(default=0)
    total_count = models.PositiveIntegerField(default=0)
    elapsed_seconds = models.PositiveIntegerField(default=0)
    answers = models.JSONField(default=dict)
    xp_awarded = models.PositiveIntegerField(default=0)
    completed_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-completed_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "client_id"],
                condition=~models.Q(client_id=""),
                name="unique_english_mock_client",
            )
        ]
        indexes = [models.Index(fields=["user", "mock_id"])]

    def __str__(self):
        return f"{self.user.username}: {self.mock_id} {self.score}/{self.max_score}"


class SkillLabSubmission(models.Model):
    """Writing, speaking, listening and exam-task self-assessment history."""

    class Kind(models.TextChoices):
        WRITING = "writing", _("Writing")
        SPEAKING = "speaking", _("Speaking")
        LISTENING = "listening", _("Listening")
        EXAM = "exam", _("Exam task")

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="english_lab_submissions"
    )
    kind = models.CharField(max_length=12, choices=Kind.choices)
    item_id = models.CharField(max_length=120)
    title = models.CharField(max_length=240, blank=True)
    level = models.CharField(max_length=2, blank=True)
    self_score = models.PositiveSmallIntegerField(null=True, blank=True)
    checklist = models.JSONField(default=list)
    reflection = models.TextField(blank=True)
    elapsed_seconds = models.PositiveIntegerField(default=0)
    client_id = models.CharField(max_length=120, blank=True, default="")
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "client_id"],
                condition=~models.Q(client_id=""),
                name="unique_english_lab_client",
            )
        ]
        indexes = [models.Index(fields=["user", "kind"])]

    def __str__(self):
        return f"{self.user.username}: {self.kind} {self.item_id}"
