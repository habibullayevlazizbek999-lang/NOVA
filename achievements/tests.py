from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from accounts.models import Profile

from .models import Achievement, UserAchievement
from .services import evaluate_achievements, get_leaderboard, get_rank


class AchievementTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user("player", "player@example.com", "Password!1234")
        self.badge = Achievement.objects.create(
            code="first-steps", name="First Steps", description="Earn 10 XP",
            criteria_type=Achievement.Criteria.XP, criteria_value=10, xp_reward=25,
        )

    def test_award_only_once_and_adds_xp(self):
        self.user.profile.add_xp(12)
        awarded = evaluate_achievements(self.user)
        self.assertEqual(len(awarded), 1)
        self.user.profile.refresh_from_db()
        self.assertEqual(self.user.profile.xp, 37)
        self.assertEqual(evaluate_achievements(self.user), [])
        self.assertEqual(UserAchievement.objects.filter(user=self.user).count(), 1)

    def test_leaderboard_ranks_by_score(self):
        other = get_user_model().objects.create_user("leader", "leader@example.com", "Password!1234")
        other.profile.add_xp(500)
        entries = get_leaderboard()
        self.assertEqual(entries[0]["user"], other)
        self.assertEqual(entries[0]["rank"], 1)
        self.assertEqual(entries[-1]["rank"], len(entries))
        self.assertEqual(get_rank(other), 1)

    def test_chained_badges_are_awarded_in_one_evaluation(self):
        Achievement.objects.filter(code="first-steps").delete()
        late = Achievement.objects.create(
            code="late-target", name="Late Target", description="Reach 300 XP",
            criteria_type=Achievement.Criteria.XP, criteria_value=300, xp_reward=0,
            sort_order=0,
        )
        early = Achievement.objects.create(
            code="early-trigger", name="Early Trigger", description="Reach 100 XP",
            criteria_type=Achievement.Criteria.XP, criteria_value=100, xp_reward=250,
            sort_order=1,
        )
        self.user.profile.add_xp(100)
        awarded = evaluate_achievements(self.user)
        self.assertIn(late, awarded)
        self.assertIn(early, awarded)
        self.user.profile.refresh_from_db()
        self.assertEqual(self.user.profile.xp, 350)

    def test_equal_scores_share_a_rank(self):
        first = get_user_model().objects.create_user("tiea", "tiea@example.com", "Password!1234")
        second = get_user_model().objects.create_user("tieb", "tieb@example.com", "Password!1234")
        first.profile.add_xp(500)
        second.profile.add_xp(500)
        entries = get_leaderboard()
        top = [entry for entry in entries if entry["score"] == 500]
        self.assertEqual(len(top), 2)
        self.assertEqual([entry["rank"] for entry in top], [1, 1])
        self.assertEqual(entries[2]["rank"], 3)

    def test_inactive_badges_are_excluded_from_rank_stats(self):
        inactive = Achievement.objects.create(
            code="inactive", name="Inactive", description="Hidden",
            criteria_type=Achievement.Criteria.XP, criteria_value=1,
            xp_reward=0, is_active=False,
        )
        UserAchievement.objects.create(user=self.user, achievement=inactive)
        entries = get_leaderboard()
        mine = next(entry for entry in entries if entry["user"] == self.user)
        self.assertEqual(mine["badges"], 0)

    def test_missing_profile_is_created_for_leaderboard(self):
        Profile.objects.filter(user=self.user).delete()
        entries = get_leaderboard()
        self.assertTrue(any(entry["user"] == self.user for entry in entries))
        self.assertTrue(Profile.objects.filter(user=self.user).exists())

    def test_inactive_user_has_no_rank(self):
        self.user.is_active = False
        self.user.save(update_fields=["is_active"])
        self.assertIsNone(get_rank(self.user))

    def test_leaderboard_page_marks_locked_and_earned_badges(self):
        self.client.login(username="player", password="Password!1234")
        Achievement.objects.create(
            code="locked-one", name="Locked One", description="Reach 500 XP",
            criteria_type=Achievement.Criteria.XP, criteria_value=500, xp_reward=10,
        )
        self.user.profile.add_xp(10)
        evaluate_achievements(self.user)
        response = self.client.get(reverse("achievements:leaderboard"))
        self.assertContains(response, "is-earned")
        self.assertContains(response, "is-locked")
