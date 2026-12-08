from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from .models import Category, Project, ProjectComment, ProjectLike


class ProjectTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user("owner", "owner@example.com", "Password!1234")
        self.other = get_user_model().objects.create_user("other", "other@example.com", "Password!1234")
        self.category = Category.objects.create(name="Artificial Intelligence", slug="ai", accent="#5b8cff")
        cache.clear()

    def make_project(self, title="Test Project", status="published"):
        return Project.objects.create(
            title=title,
            summary="A short summary",
            description="Detailed description",
            category=self.category,
            owner=self.user,
            status=status,
            tags="Django, Three.js",
        )

    def test_catalog_search_and_filter(self):
        self.make_project("Neural Engine")
        self.make_project("Hidden Draft", status="draft")
        response = self.client.get(reverse("projects:list"), {"q": "neural", "category": "ai"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Neural Engine")
        self.assertNotContains(response, "Hidden Draft")

    def test_detail_increments_views(self):
        project = self.make_project()
        response = self.client.get(project.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        project.refresh_from_db()
        self.assertEqual(project.views, 1)

    def test_like_requires_authentication(self):
        project = self.make_project()
        url = reverse("projects:like", args=[project.slug])
        self.assertEqual(self.client.post(url).status_code, 302)
        self.client.login(username="other", password="Password!1234")
        response = self.client.post(url)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["liked"])
        self.assertEqual(ProjectLike.objects.count(), 1)
        response = self.client.post(url)
        self.assertFalse(response.json()["liked"])
        self.assertEqual(ProjectLike.objects.count(), 0)

    def test_create_project_awards_xp_and_logs_activity(self):
        self.client.login(username="owner", password="Password!1234")
        before = self.user.profile.xp
        response = self.client.post(
            reverse("projects:create"),
            {
                "title": "A Brand New Thing",
                "summary": "Summary",
                "description": "How it was built and why it matters.",
                "category": self.category.id,
                "tags": "Python, WebGL",
                "difficulty": "intermediate",
                "status": "published",
            },
        )
        self.assertEqual(response.status_code, 302)
        project = Project.objects.get(title="A Brand New Thing")
        self.assertEqual(project.owner, self.user)
        self.user.profile.refresh_from_db()
        self.assertGreater(self.user.profile.xp, before)
        self.assertTrue(self.user.activities.filter(title__contains="A Brand New Thing").exists())

    def test_draft_detail_is_viewable_by_owner(self):
        self.client.login(username="owner", password="Password!1234")
        response = self.client.post(
            reverse("projects:create"),
            {
                "title": "Private Draft",
                "summary": "Summary",
                "description": "Still in progress.",
                "category": self.category.id,
                "tags": "Python",
                "difficulty": "beginner",
                "status": "draft",
            },
        )
        self.assertEqual(response.status_code, 302)
        project = Project.objects.get(title="Private Draft")
        self.assertEqual(response["Location"], project.get_absolute_url())
        self.assertEqual(self.client.get(project.get_absolute_url()).status_code, 200)
        self.client.logout()
        self.assertEqual(self.client.get(project.get_absolute_url()).status_code, 404)

    def test_catalog_uses_annotated_like_count(self):
        project = self.make_project("Liked Project")
        ProjectLike.objects.create(project=project, user=self.other)
        response = self.client.get(reverse("projects:list"))
        self.assertEqual(response.status_code, 200)
        counts = {item.slug: item.like_count for item in response.context["projects"]}
        self.assertEqual(counts[project.slug], 1)

    def test_detail_exposes_integer_view_count(self):
        project = self.make_project()
        response = self.client.get(project.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["project"].views, 1)

    def test_repeated_detail_views_are_deduplicated_per_session(self):
        project = self.make_project()
        self.client.get(project.get_absolute_url())
        self.client.get(project.get_absolute_url())
        project.refresh_from_db()
        self.assertEqual(project.views, 1)

    def test_delete_requires_owner_and_removes_project(self):
        project = self.make_project()
        url = reverse("projects:delete", args=[project.slug])
        self.client.login(username="other", password="Password!1234")
        self.assertEqual(self.client.post(url).status_code, 302)
        self.assertTrue(Project.objects.filter(pk=project.pk).exists())
        self.client.logout()
        self.client.login(username="owner", password="Password!1234")
        self.assertEqual(self.client.post(url).status_code, 302)
        self.assertFalse(Project.objects.filter(pk=project.pk).exists())

    def test_comments_require_login_and_are_rendered(self):
        project = self.make_project()
        url = reverse("projects:comment", args=[project.slug])
        self.assertEqual(self.client.post(url, {"body": "Nice work"}).status_code, 302)
        self.assertEqual(ProjectComment.objects.count(), 0)
        self.client.login(username="other", password="Password!1234")
        response = self.client.post(url, {"body": "Great approach, clear write-up."})
        self.assertEqual(response.status_code, 302)
        comment = ProjectComment.objects.get()
        self.assertEqual(comment.author, self.other)
        detail = self.client.get(project.get_absolute_url())
        self.assertContains(detail, "Great approach, clear write-up.")
        self.assertContains(detail, 'id="comments"')

    def test_comment_body_is_validated(self):
        project = self.make_project()
        self.client.login(username="other", password="Password!1234")
        response = self.client.post(
            reverse("projects:comment", args=[project.slug]), {"body": "x"}
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(ProjectComment.objects.count(), 0)

    def test_non_staff_cannot_feature_a_project(self):
        self.client.login(username="owner", password="Password!1234")
        response = self.client.post(
            reverse("projects:create"),
            {
                "title": "Honest Project",
                "summary": "Summary",
                "description": "Detailed description.",
                "category": self.category.id,
                "difficulty": "beginner",
                "status": "published",
                "featured": "on",
            },
        )
        self.assertEqual(response.status_code, 302)
        project = Project.objects.get(title="Honest Project")
        self.assertFalse(project.featured)
        form_response = self.client.get(reverse("projects:create"))
        self.assertNotIn('name="featured"', form_response.content.decode())

    def test_publishing_a_draft_awards_xp_once(self):
        self.client.login(username="owner", password="Password!1234")
        response = self.client.post(
            reverse("projects:create"),
            {
                "title": "Draft Then Publish",
                "summary": "Summary",
                "description": "Detailed description.",
                "category": self.category.id,
                "difficulty": "beginner",
                "status": "draft",
            },
        )
        self.assertEqual(response.status_code, 302)
        project = Project.objects.get(title="Draft Then Publish")
        self.user.profile.refresh_from_db()
        before = self.user.profile.xp
        self.client.post(
            reverse("projects:edit", args=[project.slug]),
            {
                "title": project.title,
                "summary": project.summary,
                "description": project.description,
                "category": self.category.id,
                "difficulty": "beginner",
                "status": "published",
            },
        )
        self.user.profile.refresh_from_db()
        self.assertEqual(self.user.profile.xp, before + 60)
        project.refresh_from_db()
        self.assertIsNotNone(project.published_at)
        self.client.post(
            reverse("projects:edit", args=[project.slug]),
            {
                "title": project.title,
                "summary": project.summary,
                "description": project.description,
                "category": self.category.id,
                "difficulty": "beginner",
                "status": "published",
            },
        )
        self.user.profile.refresh_from_db()
        self.assertEqual(self.user.profile.xp, before + 60)

    def test_unpublishing_clears_published_at(self):
        project = self.make_project()
        self.assertIsNotNone(project.published_at)
        self.client.login(username="owner", password="Password!1234")
        self.client.post(
            reverse("projects:edit", args=[project.slug]),
            {
                "title": project.title,
                "summary": project.summary,
                "description": project.description,
                "category": self.category.id,
                "difficulty": "beginner",
                "status": "draft",
            },
        )
        project.refresh_from_db()
        self.assertIsNone(project.published_at)
