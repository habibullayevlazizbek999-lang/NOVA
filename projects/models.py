"""Project catalog models."""
from django.db import models
from django.db.models import F
from django.utils import timezone
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _

from accounts.models import ActivityType, User, log_activity


class Category(models.Model):
    name = models.CharField(max_length=60, unique=True)
    slug = models.SlugField(max_length=60, unique=True)
    description = models.CharField(max_length=180, blank=True)
    icon = models.CharField(max_length=40, default="cube", help_text=_("Name of an icon in the local icon set."))
    accent = models.CharField(max_length=20, default="#5b8cff", help_text=_("Hex accent colour for this category."))

    class Meta:
        ordering = ["name"]
        verbose_name_plural = _("Categories")

    def __str__(self):
        return self.name


class Project(models.Model):
    class Status(models.TextChoices):
        PUBLISHED = "published", _("Published")
        DRAFT = "draft", _("Draft")

    class Difficulty(models.TextChoices):
        BEGINNER = "beginner", _("Beginner")
        INTERMEDIATE = "intermediate", _("Intermediate")
        ADVANCED = "advanced", _("Advanced")

    title = models.CharField(max_length=140)
    slug = models.SlugField(max_length=160, unique=True, blank=True)
    summary = models.CharField(max_length=240)
    description = models.TextField(help_text=_("Describe the problem, approach and outcome."))
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="projects")
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="projects")
    cover = models.ImageField(upload_to="project-covers/", blank=True, null=True)
    tags = models.CharField(max_length=200, blank=True, help_text=_("Comma-separated technologies"))
    demo_url = models.URLField(max_length=300, blank=True)
    repo_url = models.URLField(max_length=300, blank=True)
    difficulty = models.CharField(max_length=16, choices=Difficulty.choices, default=Difficulty.INTERMEDIATE)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.PUBLISHED)
    featured = models.BooleanField(default=False)
    views = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status", "-created_at"]),
            models.Index(fields=["category", "status"]),
            models.Index(fields=["status", "-views"]),
            models.Index(fields=["category", "status", "-created_at"]),
        ]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)[:140] or "project"
            slug, number = base, 1
            while Project.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                number += 1
                slug = f"{base}-{number}"
            self.slug = slug
        if self.status == self.Status.PUBLISHED and not self.published_at:
            self.published_at = timezone.now()
        elif self.status == self.Status.DRAFT:
            self.published_at = None
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        from django.urls import reverse

        return reverse("projects:detail", args=[self.slug])

    @property
    def tag_list(self):
        return [tag.strip() for tag in self.tags.split(",") if tag.strip()]

    def register_view(self):
        Project.objects.filter(pk=self.pk).update(views=F("views") + 1)
        # Keep the in-memory value renderable as an integer for this response.
        self.views += 1

    def log_creation(self):
        if self.status == self.Status.DRAFT:
            title = _("Saved draft “%(title)s”") % {"title": self.title[:80]}
        else:
            title = _("Published “%(title)s”") % {"title": self.title[:80]}
        log_activity(
            self.owner,
            ActivityType.PROJECT,
            title,
            _("New %(category)s project added to the catalog") % {"category": self.category.name},
            self.get_absolute_url(),
        )


class ProjectLike(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="likes")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="project_likes")
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["project", "user"], name="unique_project_like")
        ]

    def __str__(self):
        return _("%(username)s likes %(title)s") % {
            "username": self.user.username,
            "title": self.project.title,
        }


class ProjectComment(models.Model):
    """A public, moderated-by-author comment on a published project."""

    project = models.ForeignKey(
        Project, on_delete=models.CASCADE, related_name="comments"
    )
    author = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="project_comments"
    )
    body = models.TextField(max_length=2000)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["created_at"]
        indexes = [models.Index(fields=["project", "created_at"])]

    def __str__(self):
        return _("%(username)s commented on %(title)s") % {
            "username": self.author.username,
            "title": self.project.title,
        }
