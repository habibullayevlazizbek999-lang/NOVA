"""Integration tests for the NOVA English Academy."""
import json

from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone, translation
from django.utils.formats import date_format

from achievements.models import Achievement, UserAchievement
from space.models import XpGrant

from . import content, content_i18n, services
from .models import (
    DailyTaskCompletion,
    ExerciseAttempt,
    GrammarMastery,
    LessonCompletion,
    MistakeEntry,
    MockAttempt,
    PlacementSession,
    ReflectionSubmission,
    SkillLabSubmission,
    VocabularyProgress,
)
from .validation import OBJECTIVE_TYPES, public_exercise, validate_answer


class EnglishContentTests(TestCase):
    def test_curriculum_is_complete_and_valid(self):
        content._validate_content()
        payload = content.public_payload()
        self.assertEqual(payload["counts"]["levels"], 5)
        self.assertEqual(payload["counts"]["courses"], 15)
        self.assertEqual(payload["counts"]["units"], 30)
        self.assertEqual(payload["counts"]["lessons"], 84)
        self.assertEqual(payload["counts"]["exercises"], 530)
        self.assertEqual(payload["counts"]["words"], 3269)
        self.assertEqual(payload["counts"]["grammar_topics"], 46)
        self.assertEqual(payload["counts"]["placement_questions"], 32)
        self.assertEqual(payload["counts"]["ielts_tasks"], 17)
        self.assertEqual(payload["counts"]["cefr_tasks"], 16)
        self.assertEqual(content.BASE_EXERCISE_COUNT, 120)
        self.assertEqual(content.BASE_VOCAB_COUNT, 100)
        self.assertEqual(len(content.EXERCISES[: content.BASE_EXERCISE_COUNT]), 120)
        self.assertEqual(len(content.VOCAB_WORDS[: content.BASE_VOCAB_COUNT]), 100)
        self.assertTrue(all(lesson["homework"] for lesson in content.LESSONS))

    def test_public_exercises_never_expose_objective_answers(self):
        forbidden = {"answer", "acceptable", "feedback_correct", "feedback_incorrect"}
        for exercise in content.EXERCISES:
            with self.subTest(exercise=exercise["id"]):
                public = public_exercise(exercise)
                if exercise["type"] in OBJECTIVE_TYPES:
                    self.assertFalse(forbidden & set(public))
                    self.assertIn("answer_shape", public)
                else:
                    self.assertIn("model_answer", public)

    def test_every_objective_answer_validates_server_side(self):
        answers = content.answer_key_map()
        for exercise in content.EXERCISES:
            if exercise["type"] not in OBJECTIVE_TYPES:
                continue
            with self.subTest(exercise=exercise["id"]):
                correct, feedback, score, _normalized = validate_answer(
                    exercise, {"answer": answers[exercise["id"]]}
                )
                self.assertTrue(correct, feedback)
                self.assertEqual(score, int(exercise["points"]))


class EnglishNavigationTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            "englishuser", "english@example.com", "Password!1234"
        )
        self.client.login(username="englishuser", password="Password!1234")

    def test_english_pages_require_authentication(self):
        self.client.logout()
        protected = [
            reverse("english:dashboard"),
            reverse("english:curriculum"),
            reverse("english:daily"),
            reverse("english:vocabulary"),
            reverse("english:ielts"),
            reverse("english:cefr"),
            reverse("english:mock_tests"),
            reverse("english:grammar_master"),
            reverse("english:placement"),
            reverse("english:mistakes"),
            reverse("english:analytics"),
            reverse("english:writing_lab"),
            reverse("english:speaking_lab"),
            reverse("english:exercise_check"),
            reverse("english:vocabulary_status"),
            reverse("english:vocabulary_review"),
            reverse("english:vocabulary_quiz"),
            reverse("english:placement_start"),
            reverse("english:placement_answer"),
            reverse("english:reflection_submit"),
            reverse("english:lab_submit", kwargs={"kind": "writing", "entry_id": "wl-01"}),
            reverse(
                "english:mock_attempt_submit",
                kwargs={"mock_id": content.MOCK_TESTS[0]["id"]},
            ),
        ]
        for url in protected:
            with self.subTest(url=url):
                response = self.client.post(url, data="{}", content_type="application/json")
                self.assertEqual(response.status_code, 302)
                self.assertIn("/accounts/login/", response["Location"])

    def test_main_navigation_contains_academy_link(self):
        response = self.client.get(reverse("core:home"))
        self.assertContains(response, reverse("english:dashboard"))

    def test_all_english_pages_render(self):
        urls = [
            reverse("english:dashboard"),
            reverse("english:curriculum"),
            reverse("english:daily"),
            reverse("english:vocabulary"),
            reverse("english:ielts"),
            reverse("english:cefr"),
            reverse("english:mock_tests"),
            reverse("english:grammar_master"),
            reverse("english:placement"),
            reverse("english:mistakes"),
            reverse("english:analytics"),
            reverse("english:writing_lab"),
            reverse("english:speaking_lab"),
        ]
        urls += [
            reverse("english:grammar_topic", kwargs={"topic_id": topic["id"]})
            for topic in content.GRAMMAR_TOPICS
        ]
        urls += [
            reverse("english:exam_task", kwargs={"task_id": task["id"]})
            for task in content.IELTS_LIBRARY_TASKS[:2] + content.CEFR_LIBRARY_TASKS[:2]
        ]
        urls += [
            reverse("english:writing_lab_detail", kwargs={"entry_id": entry["id"]})
            for entry in content.WRITING_LAB_ENTRIES
        ]
        urls += [
            reverse("english:lab_detail", kwargs={"kind": "speaking", "entry_id": entry["id"]})
            for entry in content.SPEAKING_LAB_ENTRIES[:2]
        ]
        urls += [
            reverse("english:lab_detail", kwargs={"kind": "listening", "entry_id": entry["id"]})
            for entry in content.LISTENING_LAB_ENTRIES[:2]
        ]
        urls += [
            reverse("english:level_detail", kwargs={"level_code": level["code"]})
            for level in content.LEVELS
        ]
        urls += [
            reverse("english:course_detail", kwargs={"course_id": course["id"]})
            for course in content.COURSES
        ]
        urls += [
            reverse("english:unit_detail", kwargs={"unit_id": unit["id"]})
            for unit in content.UNITS
        ]
        urls += [
            reverse("english:lesson_detail", kwargs={"lesson_id": lesson["id"]})
            for lesson in content.LESSONS
        ]
        urls += [
            reverse(
                "english:exam_section",
                kwargs={"kind": "ielts", "section_id": section["id"]},
            )
            for section in content.IELTS_SECTIONS
        ]
        urls += [
            reverse(
                "english:exam_section",
                kwargs={"kind": "cefr", "section_id": section["id"]},
            )
            for section in content.CEFR_SECTIONS
        ]
        urls += [
            reverse("english:mock_test_detail", kwargs={"mock_id": mock["id"]})
            for mock in content.MOCK_TESTS
        ]
        for url in urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)

    def test_unknown_content_returns_404(self):
        for name, kwargs in (
            ("level_detail", {"level_code": "C2"}),
            ("course_detail", {"course_id": "missing"}),
            ("unit_detail", {"unit_id": "missing"}),
            ("lesson_detail", {"lesson_id": "missing"}),
            ("mock_test_detail", {"mock_id": "missing"}),
            ("grammar_topic", {"topic_id": "missing"}),
            ("exam_task", {"task_id": "missing"}),
            ("writing_lab_detail", {"entry_id": "missing"}),
            ("lab_detail", {"kind": "speaking", "entry_id": "missing"}),
        ):
            with self.subTest(name=name):
                self.assertEqual(self.client.get(reverse(f"english:{name}", kwargs=kwargs)).status_code, 404)

    def test_reward_endpoints_enforce_csrf(self):
        csrf_client = Client(enforce_csrf_checks=True)
        csrf_client.force_login(self.user)
        exercise = next(item for item in content.EXERCISES if item["type"] == "multiple_choice")
        response = csrf_client.post(
            reverse("english:exercise_check"),
            data=json.dumps({"exercise_id": exercise["id"], "answer": {"answer": exercise["answer"]}}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 403)


class EnglishProgressTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            "progressuser", "progress@example.com", "Password!1234"
        )
        self.client.login(username="progressuser", password="Password!1234")
        self.lesson = content.LESSONS[0]
        for exercise_id in self.lesson["exercises"]:
            exercise = content.get_exercise(exercise_id)
            if not exercise or exercise["type"] not in OBJECTIVE_TYPES:
                continue
            ExerciseAttempt.objects.create(
                user=self.user,
                exercise_id=exercise_id,
                lesson_id=self.lesson["id"],
                is_correct=True,
                score=int(exercise.get("points", 1)),
                feedback="Correct. Well done.",
            )

    def _complete_lesson(self):
        return self.client.post(
            reverse("english:complete_lesson", kwargs={"lesson_id": self.lesson["id"]}),
            {"lesson_id": self.lesson["id"]},
        )

    def test_lesson_completion_is_idempotent_and_rewards_once(self):
        first = self._complete_lesson()
        self.assertEqual(first.status_code, 302)
        self.assertEqual(LessonCompletion.objects.filter(user=self.user).count(), 1)
        completion = LessonCompletion.objects.get(user=self.user)
        self.assertEqual(completion.xp_awarded, self.lesson["xp"])
        self.assertEqual(
            XpGrant.objects.filter(
                user=self.user, reason_key=f"english:lesson:{self.lesson['id']}"
            ).count(),
            1,
        )

        second = self._complete_lesson()
        self.assertEqual(second.status_code, 302)
        self.assertEqual(LessonCompletion.objects.filter(user=self.user).count(), 1)
        self.assertEqual(
            XpGrant.objects.filter(
                user=self.user, reason_key=f"english:lesson:{self.lesson['id']}"
            ).count(),
            1,
        )

    def test_completion_awards_english_badge_once(self):
        self._complete_lesson()
        badge = Achievement.objects.get(code="english-first-lesson")
        awards = UserAchievement.objects.filter(user=self.user, achievement=badge)
        self.assertEqual(awards.count(), 1)
        self._complete_lesson()
        self.assertEqual(awards.count(), 1)

    def test_dashboard_reports_real_progress(self):
        self._complete_lesson()
        response = self.client.get(reverse("english:dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["completed_lessons"], 1)
        self.assertEqual(response.context["continue_lesson"]["id"], content.LESSONS[1]["id"])

    def test_english_badges_are_seeded(self):
        codes = set(Achievement.objects.values_list("code", flat=True))
        self.assertTrue(
            {
                "english-first-lesson",
                "english-grammar-explorer",
                "english-vocabulary-builder",
                "english-seven-day-streak",
                "english-reading-master",
                "english-writing-progress",
                "english-academy-graduate",
            }.issubset(codes)
        )


class EnglishExerciseTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            "exerciseuser", "exercise@example.com", "Password!1234"
        )
        self.client.login(username="exerciseuser", password="Password!1234")

    def _post(self, url, payload):
        return self.client.post(url, data=json.dumps(payload), content_type="application/json")

    def test_objective_answer_endpoint_checks_answers_on_server(self):
        exercise = next(item for item in content.EXERCISES if item["type"] == "multiple_choice")
        url = reverse("english:exercise_check")
        wrong = self._post(url, {"exercise_id": exercise["id"], "answer": {"answer": "__wrong__"}})
        self.assertEqual(wrong.status_code, 200)
        self.assertFalse(wrong.json()["correct"])

        correct = self._post(
            url, {"exercise_id": exercise["id"], "answer": {"answer": exercise["answer"]}}
        )
        self.assertEqual(correct.status_code, 200)
        self.assertTrue(correct.json()["correct"])
        self.assertEqual(correct.json()["score"], exercise["points"])
        self.assertTrue(
            XpGrant.objects.filter(
                user=self.user, reason_key=f"english:exercise:{exercise['id']}"
            ).exists()
        )

    def test_raw_answer_payload_does_not_cause_server_error(self):
        exercise = next(item for item in content.EXERCISES if item["type"] == "multiple_choice")
        response = self._post(
            reverse("english:exercise_check"),
            {"exercise_id": exercise["id"], "answer": exercise["answer"]},
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["correct"])

    def test_client_id_makes_submissions_idempotent(self):
        exercise = next(item for item in content.EXERCISES if item["type"] == "multiple_choice")
        url = reverse("english:exercise_check")
        payload = {
            "exercise_id": exercise["id"],
            "answer": {"answer": exercise["answer"]},
            "client_id": "fixed-client-id",
        }
        first = self._post(url, payload).json()
        payload["answer"] = {"answer": "__wrong__"}
        second = self._post(url, payload).json()
        self.assertTrue(first["correct"])
        self.assertTrue(second["already_saved"])
        self.assertEqual(ExerciseAttempt.objects.filter(user=self.user).count(), 1)
        self.assertEqual(
            XpGrant.objects.filter(
                user=self.user, reason_key=f"english:exercise:{exercise['id']}"
            ).count(),
            1,
        )

    def test_lesson_page_does_not_contain_answer_keys(self):
        lesson = next(
            lesson
            for lesson in content.LESSONS
            if any(
                content.get_exercise(ex_id)["type"] == "multiple_choice"
                for ex_id in lesson["exercises"]
            )
        )
        exercise = next(
            content.get_exercise(ex_id)
            for ex_id in lesson["exercises"]
            if content.get_exercise(ex_id)["type"] == "multiple_choice"
        )
        response = self.client.get(
            reverse("english:lesson_detail", kwargs={"lesson_id": lesson["id"]})
        )
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, f'"answer": "{exercise["answer"]}"')
        self.assertNotContains(response, exercise["feedback_correct"])

    def test_self_assessment_exercise_is_accepted_without_ai_scoring(self):
        exercise = next(item for item in content.EXERCISES if item["type"] == "writing_self")
        response = self._post(
            reverse("english:reflection_submit"),
            {
                "kind": "writing",
                "prompt_id": exercise["id"],
                "self_score": 4,
                "checklist": [exercise["checklist"][0]],
                "reflection": "I compared my answer with the model answer.",
            },
        )
        self.assertEqual(response.status_code, 200)
        submission = ReflectionSubmission.objects.get(user=self.user)
        self.assertEqual(submission.kind, "writing")
        self.assertEqual(submission.self_score, 4)
        self.assertEqual(submission.checklist, [exercise["checklist"][0]])


class EnglishDailyAndVocabularyTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            "dailyuser", "daily@example.com", "Password!1234"
        )
        self.client.login(username="dailyuser", password="Password!1234")

    def _post(self, url, payload):
        return self.client.post(url, data=json.dumps(payload), content_type="application/json")

    def test_daily_plan_expands_to_twenty_one_tasks(self):
        plan = services.daily_tasks(self.user)
        self.assertEqual(len(plan["tasks"]), 21)
        self.assertEqual(len({task["key"] for task in plan["tasks"]}), 21)
        self.assertEqual(len(plan["plan"]["vocab"]), 10)
        self.assertEqual(len(plan["plan"]["grammar"]), 5)
        self.assertEqual(len(plan["plan"]["writing"]), 3)

    def test_daily_task_completion_is_idempotent(self):
        task = next(item for item in services.daily_tasks(self.user)["tasks"] if item["type"] == "vocab")
        word = content.get_word(task["target_id"])
        first = services.review_word(
            self.user, task["target_id"], answer=word["translation"], task_key=task["key"]
        )
        second = services.review_word(
            self.user, task["target_id"], answer=word["translation"], task_key=task["key"]
        )
        self.assertTrue(first["ok"], first)
        self.assertTrue(second["ok"], second)
        self.assertTrue(first["correct"])
        self.assertEqual(first["verification"], DailyTaskCompletion.Verification.SERVER)
        self.assertEqual(DailyTaskCompletion.objects.filter(user=self.user).count(), 1)
        self.assertEqual(first["xp_awarded"], services.DAILY_TASK_XP)
        self.assertEqual(second["xp_awarded"], 0)
        self.assertEqual(
            XpGrant.objects.filter(
                user=self.user,
                reason_key=f"english:daily:{timezone.localdate()}:{task['key']}",
            ).count(),
            1,
        )

    def test_vocabulary_srs_changes_status_and_schedule(self):
        word = content.VOCAB_WORDS[0]
        services.review_word(self.user, word["id"], True)
        services.review_word(self.user, word["id"], True)
        services.review_word(self.user, word["id"], True)
        progress = VocabularyProgress.objects.get(user=self.user, word_id=word["id"])
        self.assertEqual(progress.status, VocabularyProgress.Status.LEARNED)
        self.assertGreater(progress.interval_days, 0)
        self.assertGreater(progress.due_date, timezone.localdate())

        services.review_word(self.user, word["id"], False)
        progress.refresh_from_db()
        self.assertEqual(progress.status, VocabularyProgress.Status.DIFFICULT)
        self.assertEqual(progress.interval_days, 0)

    def test_vocabulary_status_endpoint_updates_progress(self):
        word = content.VOCAB_WORDS[0]
        response = self._post(
            reverse("english:vocabulary_status"),
            {"word_id": word["id"], "status": "learned"},
        )
        self.assertEqual(response.status_code, 200)
        progress = VocabularyProgress.objects.get(user=self.user, word_id=word["id"])
        self.assertEqual(progress.status, "learned")

    def test_writing_prompt_reflection_rewards_once(self):
        prompt = content.WRITING_PROMPTS[0]
        url = reverse("english:reflection_submit")
        payload = {
            "kind": "writing",
            "prompt_id": prompt["id"],
            "self_score": 5,
            "checklist": [prompt["checklist"][0]],
            "reflection": "I checked every sentence against the model answer.",
        }
        self.assertEqual(self._post(url, payload).status_code, 200)
        self.assertEqual(self._post(url, payload).status_code, 200)
        self.assertEqual(
            XpGrant.objects.filter(
                user=self.user, reason_key=f"english:writing:{prompt['id']}"
            ).count(),
            1,
        )


class EnglishTwentyTests(TestCase):
    """Regression coverage for Academy 2.0 integrity and new learning flows."""

    def setUp(self):
        self.user = get_user_model().objects.create_user(
            "twentuser", "twenty@example.com", "Password!1234"
        )
        self.client.login(username="twentuser", password="Password!1234")

    def _post(self, url, payload):
        return self.client.post(url, data=json.dumps(payload), content_type="application/json")

    def test_grammar_mastery_comes_from_objective_attempts(self):
        topic = content.GRAMMAR_TOPICS[0]
        answers = content.answer_key_map()
        expected = 0
        for exercises in topic["practice"].values():
            for exercise in exercises:
                response = self._post(
                    reverse("english:exercise_check"),
                    {
                        "exercise_id": exercise["id"],
                        "answer": {"answer": answers[exercise["id"]]},
                    },
                )
                self.assertEqual(response.status_code, 200, response.content)
                self.assertTrue(response.json()["correct"])
                expected += 1
        first_exercise = next(iter(topic["practice"].values()))[0]
        self._post(
            reverse("english:exercise_check"),
            {
                "exercise_id": first_exercise["id"],
                "answer": {"answer": answers[first_exercise["id"]]},
            },
        )
        expected += 1
        state = GrammarMastery.objects.get(user=self.user, topic_id=topic["id"])
        self.assertTrue(
            state.mastered,
            {
                "correct": state.correct_attempts,
                "total": state.total_attempts,
                "score": state.mastery_score,
            },
        )
        self.assertEqual(state.total_attempts, expected)
        self.assertEqual(state.correct_attempts, expected)
        self.assertGreater(state.mastery_score, 0)
        context = services.grammar_mastery_context(self.user)
        self.assertGreaterEqual(context["mastered"], 1)
        self.assertEqual(context["total"], len(content.GRAMMAR_TOPICS))

    def test_placement_ignores_client_reported_correctness(self):
        started = self._post(
            reverse("english:placement_start"), {"client_id": "placement-once"}
        ).json()
        first_question = started["question"]
        self.assertNotIn("answer", first_question["exercise"])
        question = content.get_placement_question(first_question["question_id"])
        response = self._post(
            reverse("english:placement_answer"),
            {
                "session_id": started["session_id"],
                "question_id": question["id"],
                "answer": {"answer": "__wrong__"},
                "correct": True,
                "score": 100,
                "estimated_level": "C1",
            },
        ).json()
        self.assertFalse(response["correct"])

        while not response.get("completed"):
            current = response["question"]
            question = content.get_placement_question(current["question_id"])
            response = self._post(
                reverse("english:placement_answer"),
                {
                    "session_id": started["session_id"],
                    "question_id": question["id"],
                    "answer": {"answer": question["exercise"]["answer"]},
                },
            ).json()
            self.assertTrue(response["ok"], response)

        session = PlacementSession.objects.get(pk=started["session_id"])
        self.assertEqual(session.status, PlacementSession.Status.COMPLETED)
        self.assertEqual(session.answered_count, services.PLACEMENT_QUESTIONS_PER_SESSION)
        self.assertEqual(session.correct_count, services.PLACEMENT_QUESTIONS_PER_SESSION - 1)
        self.assertEqual(response["result"]["estimated_level"], session.estimated_level)

    def test_mistake_notebook_records_wrong_answers_and_retries(self):
        exercise = next(
            item
            for item in content.EXERCISES
            if item["type"] in OBJECTIVE_TYPES and item["id"] in content.answer_key_map()
        )
        answer = content.answer_key_map()[exercise["id"]]
        url = reverse("english:exercise_check")
        self._post(url, {"exercise_id": exercise["id"], "answer": {"answer": "__wrong__"}})
        entry = MistakeEntry.objects.get(user=self.user, exercise_id=exercise["id"])
        self.assertFalse(entry.resolved)
        self.assertEqual(entry.correct_answer["answer"], answer)

        retry = self._post(url, {"exercise_id": exercise["id"], "answer": {"answer": answer}})
        self.assertTrue(retry.json()["correct"])
        entry.refresh_from_db()
        self.assertTrue(entry.resolved)
        self.assertEqual(entry.correct_retry_count, 1)
        self.assertTrue(entry.events.filter(is_correct=False).exists())

    def test_mock_attempt_is_graded_server_side_and_idempotent(self):
        mock = content.MOCK_TESTS[0]
        answers = content.answer_key_map()
        submitted = {
            exercise_id: {"answer": answers[exercise_id]}
            for exercise_id in mock["exercise_ids"]
            if exercise_id in answers
        }
        first_id = next(iter(submitted))
        first_exercise = content.get_exercise(first_id)
        expected_score = sum(
            int(content.get_exercise(exercise_id).get("points", 1))
            for exercise_id in submitted
            if exercise_id != first_id
        )
        submitted[first_id] = {"answer": "__wrong__"}
        url = reverse("english:mock_attempt_submit", kwargs={"mock_id": mock["id"]})
        result = self._post(
            url,
            {
                "answers": submitted,
                "elapsed_seconds": 42,
                "client_id": "mock-once",
                "score": 9999,
            },
        ).json()
        self.assertTrue(result["ok"])
        self.assertEqual(result["score"], expected_score)
        self.assertEqual(result["correct_count"], len(submitted) - 1)
        self.assertLess(result["score"], result["max_score"])

        again = self._post(
            url, {"answers": {}, "client_id": "mock-once", "score": 0}
        ).json()
        self.assertTrue(again["already_saved"])
        self.assertEqual(again["score"], result["score"])
        self.assertEqual(MockAttempt.objects.filter(user=self.user).count(), 1)
        self.assertEqual(
            XpGrant.objects.filter(
                user=self.user, reason_key__startswith="english:mock:"
            ).count(),
            1,
        )

    def test_lab_submission_is_self_assessed_and_idempotent(self):
        entry = content.WRITING_LAB_ENTRIES[0]
        url = reverse("english:lab_submit", kwargs={"kind": "writing", "entry_id": entry["id"]})
        payload = {
            "self_score": 4,
            "checklist": [],
            "reflection": "I compared my draft with the model answer.",
            "elapsed_seconds": 90,
            "client_id": "lab-once",
        }
        first = self._post(url, payload).json()
        self.assertTrue(first["ok"])
        payload["self_score"] = 1
        second = self._post(url, payload).json()
        self.assertTrue(second["already_saved"])
        submission = SkillLabSubmission.objects.get(user=self.user)
        self.assertEqual(submission.self_score, 4)
        self.assertEqual(submission.item_id, entry["id"])
        self.assertFalse(hasattr(submission, "ai_score"))

    def test_analytics_is_backed_by_real_progress(self):
        exercises = [
            item
            for item in content.EXERCISES
            if item["type"] in OBJECTIVE_TYPES and item["id"] in content.answer_key_map()
        ][:2]
        answers = content.answer_key_map()
        self._post(
            reverse("english:exercise_check"),
            {
                "exercise_id": exercises[0]["id"],
                "answer": {"answer": answers[exercises[0]["id"]]},
            },
        )
        self._post(
            reverse("english:exercise_check"),
            {"exercise_id": exercises[1]["id"], "answer": {"answer": "__wrong__"}},
        )
        context = services.analytics_context(self.user)
        self.assertEqual(context["attempt_count"], 2)
        self.assertEqual(context["accuracy"], 50)
        self.assertEqual(context["mistakes"]["open"], 1)
        self.assertEqual(context["lessons_completed"], 0)
        self.assertTrue(context["revision_areas"])

    def test_vocabulary_quiz_hides_answers_and_checks_server_side(self):
        word = content.VOCAB_WORDS[0]
        response = self.client.get(reverse("english:vocabulary_quiz"), {"word_id": word["id"]})
        self.assertEqual(response.status_code, 200)
        quiz = response.json()["quiz"]
        self.assertEqual(quiz["word_id"], word["id"])
        for forbidden in ("answer", "acceptable", "feedback_correct", "feedback_incorrect"):
            self.assertNotIn(forbidden, quiz)

        url = reverse("english:vocabulary_review")
        wrong = self._post(url, {"word_id": word["id"], "answer": "__wrong__"}).json()
        self.assertFalse(wrong["correct"])
        correct = self._post(
            url, {"word_id": word["id"], "answer": word["translation"]}
        ).json()
        self.assertTrue(correct["correct"])
        progress = VocabularyProgress.objects.get(user=self.user, word_id=word["id"])
        self.assertEqual(progress.server_review_count, 2)
        self.assertEqual(progress.server_correct_count, 1)

    def test_daily_task_reward_rejects_mismatched_exercise(self):
        task = next(
            item for item in services.daily_tasks(self.user)["tasks"] if item["type"] == "grammar"
        )
        mismatch = next(
            item
            for item in content.EXERCISES
            if item["type"] in OBJECTIVE_TYPES and item["id"] != task["target_id"]
        )
        response = self._post(
            reverse("english:exercise_check"),
            {
                "exercise_id": mismatch["id"],
                "answer": {"answer": content.answer_key_map()[mismatch["id"]]},
                "task_key": task["key"],
            },
        )
        self.assertEqual(response.status_code, 400)
        self.assertFalse(DailyTaskCompletion.objects.filter(user=self.user).exists())

    def test_new_public_content_never_includes_answer_keys(self):
        forbidden = {"answer", "acceptable", "feedback_correct", "feedback_incorrect"}
        for topic in content.GRAMMAR_TOPICS:
            public = content.grammar_library.public_topic_payload(topic)
            for exercises in public["practice"].values():
                for exercise in exercises:
                    with self.subTest(exercise=exercise["id"]):
                        self.assertFalse(forbidden & set(exercise))
        for task in content.IELTS_LIBRARY_TASKS + content.CEFR_LIBRARY_TASKS:
            public = services.public_exam_task(task)
            for view in public["views"]:
                with self.subTest(task=task["id"], exercise=view["data"]["id"]):
                    self.assertFalse(forbidden & set(view["data"]))

    def test_listening_is_labelled_as_browser_synthesis(self):
        hub = self.client.get(reverse("english:speaking_lab"))
        self.assertContains(hub, "browser-generated (synthesized) speech")
        self.assertContains(hub, "There is no real audio file")
        entry = content.LISTENING_LAB_ENTRIES[0]
        detail = self.client.get(
            reverse("english:lab_detail", kwargs={"kind": "listening", "entry_id": entry["id"]})
        )
        self.assertContains(detail, "Synthesized browser speech")
        self.assertContains(detail, "Sintezlangan nutq (transkriptdan)")
        self.assertNotContains(detail, "<source src=")


class EnglishLocalizationTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            "languser", "lang@example.com", "Password!1234"
        )
        self.client.login(username="languser", password="Password!1234")

    def tearDown(self):
        # LocaleMiddleware activates the language of the last request and does
        # not reset it, so keep language state isolated between tests.
        translation.activate("en")

    def test_dashboard_interface_follows_active_language(self):
        with translation.override("uz"):
            response = self.client.get(reverse("english:dashboard"))
            self.assertContains(response, "Boshqaruv paneli")
            self.assertContains(response, "Ingliz tili o‘qish boshqaruv panelingiz")
        with translation.override("ru"):
            response = self.client.get(reverse("english:dashboard"))
            self.assertContains(response, "Панель управления")
            self.assertContains(response, "Панель изучения английского")

    def test_new_academy_pages_localize_interface(self):
        names = [
            "grammar_master",
            "placement",
            "mistakes",
            "analytics",
            "writing_lab",
            "speaking_lab",
        ]
        expectations = {
            "uz": ("Grammatika ustasi", "Joylashtirish", "Xatolar"),
            "ru": ("Мастер грамматики", "Определение уровня", "Ошибки"),
        }
        for name in names:
            for language, expected in expectations.items():
                with self.subTest(name=name, language=language):
                    with translation.override(language):
                        url = reverse(f"english:{name}")
                    self.assertTrue(url.startswith(f"/{language}/"))
                    response = self.client.get(url)
                    for text in expected:
                        self.assertContains(response, text)

    def test_weekly_labels_are_localized(self):
        today = timezone.localdate()
        services.complete_daily_task(
            self.user,
            services.daily_tasks(self.user, today)["tasks"][0]["key"],
            today,
        )
        with translation.override("en"):
            english_label = date_format(today, "D")
        with translation.override("ru"):
            labels = [day["label"] for day in services.weekly_progress(self.user)]
            self.assertEqual(labels[-1], date_format(today, "D"))
            self.assertNotEqual(labels[-1], english_label)
            self.assertFalse(labels[-1].isascii())
        self.assertTrue(all(label for label in labels))


class EnglishRussianContentTests(TestCase):
    """Russian content layer: real pages must change, EN/UZ must not regress."""

    def setUp(self):
        self.user = get_user_model().objects.create_user(
            "rucontent", "rucontent@example.com", "Password!1234"
        )
        self.client.login(username="rucontent", password="Password!1234")
        self.topic = next(t for t in content.GRAMMAR_TOPICS if t.get("id") == "present-simple")
        self.ru_title = "Настоящее простое время"
        self.ru_summary = "Настоящее простое время описывает привычки и повторяющиеся действия."
        content_i18n.add_catalog_translations(
            {
                self.topic["title_uz"]: self.ru_title,
                self.topic["summary_uz"]: self.ru_summary,
                "word:hello": "привет",
                "example:hello": "Привет, меня зовут Азиз.",
            }
        )

    def tearDown(self):
        content_i18n.reset_catalog_translations()
        translation.activate("en")

    def test_content_value_uses_russian_catalog_only_for_ru(self):
        item = {"title": "My School Day", "title_uz": "Mening maktab kunim"}
        content_i18n.add_catalog_translations({"My School Day": "Мой школьный день"})
        with translation.override("en"):
            self.assertEqual(content_i18n.content_value(item, "title"), "My School Day")
        with translation.override("uz"):
            self.assertEqual(content_i18n.content_value(item, "title"), "Mening maktab kunim")
        with translation.override("ru"):
            self.assertEqual(content_i18n.content_value(item, "title"), "Мой школьный день")

    def test_vocabulary_helpers_translate_gloss_and_example_for_ru(self):
        word = {
            "word": "hello",
            "translation": "salom",
            "example_translation": "Assalomu alaykum, ismim Aziz.",
        }
        with translation.override("en"):
            self.assertEqual(content_i18n.word_translation(word), "salom")
            self.assertEqual(
                content_i18n.word_example_translation(word), "Assalomu alaykum, ismim Aziz."
            )
        with translation.override("uz"):
            self.assertEqual(content_i18n.word_translation(word), "salom")
        with translation.override("ru"):
            self.assertEqual(content_i18n.word_translation(word), "привет")
            self.assertEqual(content_i18n.word_example_translation(word), "Привет, меня зовут Азиз.")

    def test_russian_grammar_content_is_translated(self):
        ru = self.client.get("/ru/english/grammar/present-simple/")
        self.assertEqual(ru.status_code, 200)
        self.assertContains(ru, self.ru_title)
        self.assertContains(ru, self.ru_summary)
        self.assertNotContains(ru, self.topic["title_uz"])

    def test_english_and_uzbek_grammar_content_are_unchanged(self):
        en = self.client.get("/english/grammar/present-simple/")
        uz = self.client.get("/uz/english/grammar/present-simple/")
        self.assertContains(en, "Present Simple")
        self.assertContains(en, self.topic["title_uz"])
        self.assertContains(uz, self.topic["title_uz"])
        self.assertNotContains(en, self.ru_title)
        self.assertNotContains(uz, self.ru_title)

    def test_language_switch_keeps_page_and_changes_lesson_content(self):
        start = "/english/grammar/present-simple/"
        for language, prefix, expected in (
            ("ru", "/ru", self.ru_title),
            ("uz", "/uz", self.topic["title_uz"]),
            ("en", "", "Present Simple"),
        ):
            with self.subTest(language=language):
                response = self.client.post(
                    reverse("set_language"), {"language": language, "next": start}
                )
                self.assertEqual(response.status_code, 302)
                self.assertEqual(response["Location"], prefix + start)
                page = self.client.get(response["Location"])
                self.assertContains(page, expected)

    def test_daily_quiz_shows_russian_labels_but_keeps_answer_values(self):
        word = next(
            w for w in content.VOCAB_WORDS if w.get("word", "").lower() == "hello"
        )
        with translation.override("ru"):
            quiz = services.vocabulary_quiz(self.user, word["id"])
        self.assertEqual(quiz["word"], "hello")
        self.assertIn("привет", [o["label"] for o in quiz["options"]])
        correct = [o for o in quiz["options"] if o["value"] == word["translation"]]
        self.assertEqual(len(correct), 1)
        self.assertEqual(correct[0]["label"], "привет")

    def test_russian_catalog_is_populated(self):
        self.assertGreaterEqual(len(content_i18n._catalog()), 500)
