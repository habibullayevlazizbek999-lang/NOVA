import json

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

from accounts.models import Profile, UserActivity
from achievements.models import Achievement, QuizAttempt, UserAchievement
from ai_assistant.models import Conversation
from core.world_content import QUIZ_QUESTIONS
from projects.models import Category, Project


@override_settings(AI_API_KEY="")
class APITests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user("apiuser", "api@example.com", "Password!1234")
        self.category = Category.objects.create(name="3D", slug="3d")
        Project.objects.create(
            title="Visible Project", summary="Public", description="Details",
            category=self.category, owner=self.user, status="published"
        )
        Project.objects.create(
            title="Secret Draft", summary="Hidden", description="Details",
            category=self.category, owner=self.user, status="draft"
        )
        Achievement.objects.create(code="first", name="First", criteria_value=1)

    def test_public_endpoints(self):
        for name in ["api:root", "api:stats", "api:leaderboard"]:
            self.assertEqual(self.client.get(reverse(name)).status_code, 200)
        response = self.client.get(reverse("api:project-list"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["count"], 1)

    def test_private_endpoints_require_authentication(self):
        for name in ["api:me", "api:activity-list", "api:my-badges", "api:conversation-list"]:
            with self.subTest(name=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 403)
        response = self.client.post(reverse("api:chat"), {"message": "hi"})
        self.assertEqual(response.status_code, 403)

    def test_authenticated_endpoints(self):
        self.client.login(username="apiuser", password="Password!1234")
        self.assertEqual(self.client.get(reverse("api:me")).status_code, 200)
        self.assertEqual(self.client.get(reverse("api:conversation-list")).status_code, 200)
        response = self.client.post(reverse("api:chat"), {"message": "hi"})
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json()["code"], "ai_not_configured")

    def test_project_search_and_ordering(self):
        response = self.client.get(reverse("api:project-list"), {"search": "Visible"})
        self.assertEqual(response.json()["count"], 1)
        response = self.client.get(reverse("api:project-list"), {"category": "3d"})
        self.assertEqual(response.json()["count"], 1)

    def test_invalid_leaderboard_sort_is_rejected(self):
        response = self.client.get(reverse("api:leaderboard"), {"sort": "drop-table"})
        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.json())

    def test_api_rename_is_owner_scoped(self):
        conversation = Conversation.objects.create(user=self.user, title="Old API title")
        self.client.login(username="apiuser", password="Password!1234")
        url = reverse("api:conversation-detail", args=[conversation.id])
        response = self.client.patch(
            url,
            data=json.dumps({"title": "Renamed via API"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        conversation.refresh_from_db()
        self.assertEqual(conversation.title, "Renamed via API")

        other = get_user_model().objects.create_user(
            "apioutsider", "apioutsider@example.com", "Password!1234"
        )
        foreign = Conversation.objects.create(user=other, title="Foreign")
        response = self.client.patch(
            reverse("api:conversation-detail", args=[foreign.id]),
            data=json.dumps({"title": "Hacked"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 404)
        foreign.refresh_from_db()
        self.assertEqual(foreign.title, "Foreign")


class QuizAttemptAPITests(TestCase):
    """The quiz must be real, server-validated, persistent and idempotent."""

    def setUp(self):
        self.user = get_user_model().objects.create_user(
            "quizuser", "quiz@example.com", "Password!1234"
        )
        self.url = reverse("api:quiz-attempts")
        self.client.login(username="quizuser", password="Password!1234")

    def build_payload(self, difficulty="beginner", correct=True, client_id="attempt-0001"):
        answers = []
        for question in QUIZ_QUESTIONS[difficulty][:5]:
            if correct:
                answer_id = question["correct"]
            else:
                answer_id = next(
                    option["id"] for option in question["options"]
                    if option["id"] != question["correct"]
                )
            answers.append({"question_id": question["id"], "answer_id": answer_id})
        return {
            "difficulty": difficulty,
            "client_id": client_id,
            "duration_seconds": 42,
            "answers": answers,
        }

    def post_payload(self, payload):
        return self.client.post(
            self.url, data=json.dumps(payload), content_type="application/json"
        )

    def test_quiz_endpoint_requires_authentication(self):
        self.client.logout()
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.assertEqual(
            self.post_payload(self.build_payload()).status_code, 403
        )
        endpoints = self.client.get(reverse("api:root")).json()["endpoints"]
        self.assertEqual(
            endpoints["quiz_attempts"], "/api/v1/quiz/attempts/ (auth, GET, POST)"
        )

    def test_server_recomputes_score_and_ignores_client_claims(self):
        payload = self.build_payload()
        payload.update({"score": 0, "correct_answers": 0, "xp_awarded": 9999})
        response = self.post_payload(payload)
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertEqual(data["score"], 100)
        self.assertEqual(data["correct_answers"], 5)
        self.assertEqual(data["total_questions"], 5)
        self.assertEqual(data["xp_awarded"], 10)
        self.assertFalse(data["already_saved"])
        self.assertTrue(
            any(badge["code"] == "solar-quiz-rookie" for badge in data["awarded_badges"])
        )

        attempt = QuizAttempt.objects.get(client_id="attempt-0001")
        self.assertEqual(attempt.user, self.user)
        self.assertEqual(attempt.score, 100)
        self.assertEqual(attempt.duration_seconds, 42)
        self.assertEqual(len(attempt.answers), 5)
        self.assertTrue(all(answer["correct"] for answer in attempt.answers))

        activity = UserActivity.objects.filter(
            user=self.user, activity_type="world"
        ).first()
        self.assertIsNotNone(activity)
        self.assertEqual(activity.metadata["quiz_score"], 100)

    def test_invalid_answers_are_rejected_without_saving(self):
        bad_option = self.build_payload()
        bad_option["answers"][0]["answer_id"] = "not-a-real-option"
        bad_question = self.build_payload(client_id="attempt-bad-question")
        bad_question["answers"][0]["question_id"] = "unknown-question"
        duplicate_question = self.build_payload(client_id="attempt-duplicate")
        duplicate_question["answers"][1] = dict(duplicate_question["answers"][0])
        bad_client_id = self.build_payload(client_id="bad id!")
        too_few = self.build_payload()
        too_few["answers"] = too_few["answers"][:2]

        for payload in (bad_option, bad_question, duplicate_question, bad_client_id, too_few):
            with self.subTest(client_id=payload["client_id"]):
                self.assertEqual(self.post_payload(payload).status_code, 400)
        self.assertEqual(QuizAttempt.objects.count(), 0)
        self.assertEqual(Profile.objects.get(user=self.user).xp, 0)

    def test_retries_are_idempotent_and_do_not_grant_xp_twice(self):
        first = self.post_payload(self.build_payload(client_id="retry-0001"))
        self.assertEqual(first.status_code, 201)
        xp_after_first = Profile.objects.get(user=self.user).xp

        retry = self.post_payload(self.build_payload(client_id="retry-0001"))
        self.assertEqual(retry.status_code, 200)
        self.assertTrue(retry.json()["already_saved"])
        self.assertEqual(QuizAttempt.objects.count(), 1)
        self.assertEqual(Profile.objects.get(user=self.user).xp, xp_after_first)

    def test_mastery_badges_follow_three_distinct_difficulties(self):
        for difficulty, client_id in (
            ("beginner", "master-0001"),
            ("intermediate", "master-0002"),
            ("advanced", "master-0003"),
        ):
            response = self.post_payload(
                self.build_payload(difficulty=difficulty, client_id=client_id)
            )
            self.assertEqual(response.status_code, 201)

        codes = set(
            UserAchievement.objects.filter(user=self.user).values_list(
                "achievement__code", flat=True
            )
        )
        self.assertIn("solar-quiz-rookie", codes)
        self.assertIn("orbital-analyst", codes)
        self.assertIn("cosmic-scholar", codes)

    def test_history_is_scoped_to_the_signed_in_user(self):
        self.post_payload(self.build_payload(client_id="history-0001"))
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)

        other = get_user_model().objects.create_user(
            "otherquiz", "otherquiz@example.com", "Password!1234"
        )
        self.client.force_login(other)
        self.assertEqual(self.client.get(self.url).json(), [])
