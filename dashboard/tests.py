from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone, translation
from django.utils.formats import date_format

from accounts.models import ActivityType, log_activity
from achievements.models import Achievement


class DashboardTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            "dashuser", "dash@example.com", "Password!1234"
        )
        self.client.login(username="dashuser", password="Password!1234")

    def test_metric_values_are_rendered_without_javascript(self):
        self.user.profile.add_xp(310)
        response = self.client.get(reverse("dashboard:index"))
        self.assertContains(response, 'data-count="310">310</strong>')
        self.assertEqual(response.context["profile"].xp, 310)

    def test_activity_weekday_labels_follow_active_language(self):
        with translation.override("ru"):
            response = self.client.get(reverse("dashboard:index"))
            expected = date_format(timezone.localdate() - timedelta(days=6), "D")
            labels = [item["label"] for item in response.context["activity_chart"]]
            self.assertEqual(labels[0], expected)
            self.assertContains(response, expected)

    def test_next_milestones_are_sorted_by_progress(self):
        self.user.profile.add_xp(7)
        Achievement.objects.create(
            code="far", name="Far Goal", description="Reach 1000 XP",
            criteria_type=Achievement.Criteria.XP, criteria_value=1000,
            xp_reward=10, sort_order=0,
        )
        near = Achievement.objects.create(
            code="near", name="Near Goal", description="Reach 10 XP",
            criteria_type=Achievement.Criteria.XP, criteria_value=10,
            xp_reward=10, sort_order=5,
        )
        response = self.client.get(reverse("dashboard:index"))
        self.assertEqual(response.context["next_badges"][0]["achievement"], near)

    def test_empty_badge_catalog_has_honest_message(self):
        # This test specifically covers the empty-catalog branch. Seed badges
        # from other features are cleared so the precondition is explicit.
        Achievement.objects.all().delete()
        response = self.client.get(reverse("dashboard:index"))
        self.assertContains(response, "No badges have been configured yet.")

    def test_chained_awards_are_visible_on_first_request(self):
        Achievement.objects.create(
            code="late", name="Late", description="Reach 300 XP",
            criteria_type=Achievement.Criteria.XP, criteria_value=300,
            xp_reward=0, sort_order=0,
        )
        Achievement.objects.create(
            code="early", name="Early", description="Reach 100 XP",
            criteria_type=Achievement.Criteria.XP, criteria_value=100,
            xp_reward=250, sort_order=1,
        )
        self.user.profile.add_xp(100)
        response = self.client.get(reverse("dashboard:index"))
        self.assertEqual(response.context["profile"].xp, 350)
        self.assertEqual(response.context["badge_count"], 2)

    def test_activity_breakdown_is_displayed(self):
        log_activity(self.user, ActivityType.PROJECT, "Published a project")
        response = self.client.get(reverse("dashboard:index"))
        self.assertContains(response, "Activity breakdown")
        labels = [item["label"] for item in response.context["activity_breakdown"]]
        self.assertIn(str(ActivityType.PROJECT.label), labels)
