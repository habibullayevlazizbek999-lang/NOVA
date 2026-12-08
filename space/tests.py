"""Persistence, validation and isolation tests for the space modules."""
import io
import json
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError, URLError

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from achievements.models import Achievement, QuizAttempt, UserAchievement
from accounts.models import Profile
from core.world_content import DAILY_FACTS, PLANET_IDS, TOUR_IDS

from .models import (
    DailyChallengeCompletion,
    LearningEvent,
    LibraryItem,
    TourCompletion,
    XpGrant,
)
from .external_data import get_science_feed
from .views import daily_targets


class SpaceAPITests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            "spaceuser", "space@example.com", "Password!1234"
        )
        self.client.login(username="spaceuser", password="Password!1234")
        self.profile_url = reverse("api:space:profile")
        self.badges_url = reverse("api:space:badges")
        self.analytics_url = reverse("api:space:analytics")
        self.challenge_url = reverse("api:space:daily-challenges")
        self.events_url = reverse("api:space:learning-event-list")
        self.tours_url = reverse("api:space:tour-completion-list")
        self.library_url = reverse("api:space:library-list")

    def post_json(self, url, payload):
        return self.client.post(url, data=json.dumps(payload), content_type="application/json")

    def test_private_endpoints_require_authentication(self):
        self.client.logout()
        for url in (
            self.profile_url, self.badges_url, self.analytics_url,
            self.challenge_url, self.events_url, self.tours_url, self.library_url,
        ):
            with self.subTest(url=url):
                self.assertIn(self.client.get(url).status_code, (403, 401))

    def test_learning_event_validates_catalog_and_is_idempotent(self):
        bad = self.post_json(self.events_url, {"event_type": "body", "entry_key": "not-a-planet"})
        self.assertEqual(bad.status_code, 400)
        self.assertEqual(LearningEvent.objects.count(), 0)

        payload = {"event_type": "body", "entry_key": PLANET_IDS[0]}
        first = self.post_json(self.events_url, payload)
        self.assertEqual(first.status_code, 201)
        self.assertEqual(first.json()["xp_awarded"], 5)
        xp_after_first = Profile.objects.get(user=self.user).xp

        retry = self.post_json(self.events_url, payload)
        self.assertEqual(retry.status_code, 200)
        self.assertTrue(retry.json()["already_recorded"])
        self.assertEqual(LearningEvent.objects.count(), 1)
        self.assertEqual(Profile.objects.get(user=self.user).xp, xp_after_first)

    def test_first_time_xp_is_never_paid_twice_on_a_later_day(self):
        payload = {"event_type": "galaxy", "entry_key": "sirius"}
        self.assertEqual(self.post_json(self.events_url, payload).status_code, 201)
        event = LearningEvent.objects.get(user=self.user, entry_key="sirius")
        event.event_date = timezone.localdate() - timezone.timedelta(days=1)
        event.save(update_fields=["event_date"])
        retry = self.post_json(self.events_url, payload)
        self.assertEqual(retry.status_code, 201)
        self.assertEqual(retry.json()["xp_awarded"], 0)
        self.assertEqual(XpGrant.objects.filter(user=self.user).count(), 1)
        self.assertEqual(
            Profile.objects.get(user=self.user).xp,
            5 + UserAchievement.objects.filter(user=self.user).count() * 0,
        )

    def test_library_is_user_scoped_validated_and_editable(self):
        bad = self.post_json(self.library_url, {"item_type": "planet", "item_key": "pluto"})
        self.assertEqual(bad.status_code, 400)
        created = self.post_json(self.library_url, {"item_type": "planet", "item_key": "earth"})
        self.assertEqual(created.status_code, 201)
        item_id = created.json()["id"]
        retry = self.post_json(self.library_url, {"item_type": "planet", "item_key": "earth"})
        self.assertEqual(retry.status_code, 200)
        self.assertEqual(LibraryItem.objects.filter(user=self.user).count(), 1)

        note = self.post_json(self.library_url, {
            "item_type": "note", "item_key": "note-abc12345",
            "title": "My note", "note": "Remember the distance units.",
        })
        self.assertEqual(note.status_code, 201)
        note_id = note.json()["id"]
        detail = reverse("api:space:library-detail", args=[note_id])
        patched = self.client.patch(
            detail, data=json.dumps({"note": "Updated"}),
            content_type="application/json",
        )
        self.assertEqual(patched.status_code, 200)
        self.assertEqual(LibraryItem.objects.get(pk=note_id).note, "Updated")

        other = get_user_model().objects.create_user("spaceother", "other@example.com", "Password!1234")
        self.client.force_login(other)
        self.assertEqual(self.client.get(reverse("api:space:library-detail", args=[item_id])).status_code, 404)
        self.assertEqual(self.client.delete(reverse("api:space:library-detail", args=[item_id])).status_code, 404)

    def test_tour_completion_pays_once_but_logs_replays(self):
        payload = {"tour_id": TOUR_IDS[0]}
        first = self.post_json(self.tours_url, payload)
        self.assertEqual(first.status_code, 201)
        self.assertEqual(first.json()["xp_awarded"], 25)
        replay = self.post_json(self.tours_url, payload)
        self.assertEqual(replay.status_code, 200)
        self.assertEqual(replay.json()["xp_awarded"], 25)
        self.assertEqual(TourCompletion.objects.count(), 1)
        self.assertEqual(XpGrant.objects.filter(user=self.user, reason_key__startswith="tour:").count(), 1)
        self.assertEqual(
            LearningEvent.objects.filter(user=self.user, event_type="tour", entry_key=TOUR_IDS[0]).count(), 1
        )

    def test_daily_challenge_respects_requirements_and_date(self):
        today = timezone.localdate()
        targets = daily_targets(today)
        response = self.client.get(self.challenge_url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["date"], today.isoformat())
        self.assertEqual(len(response.json()["challenges"]), 5)

        locked = self.post_json(self.challenge_url, {"challenge_key": "explore-mission"})
        self.assertEqual(locked.status_code, 400)

        self.assertEqual(self.post_json(self.events_url, {
            "event_type": "mission", "entry_key": targets["explore-mission"]["key"],
        }).status_code, 201)
        complete = self.post_json(self.challenge_url, {"challenge_key": "explore-mission"})
        self.assertEqual(complete.status_code, 201)
        self.assertEqual(complete.json()["xp_awarded"], 15)
        self.assertEqual(DailyChallengeCompletion.objects.count(), 1)

        retry = self.post_json(self.challenge_url, {"challenge_key": "explore-mission"})
        self.assertEqual(retry.status_code, 200)
        self.assertTrue(retry.json()["already_completed"])
        self.assertEqual(XpGrant.objects.filter(user=self.user, reason_key__startswith="challenge:").count(), 1)

        completion = DailyChallengeCompletion.objects.get(user=self.user)
        completion.challenge_date = today - timezone.timedelta(days=1)
        completion.save(update_fields=["challenge_date"])
        self.assertEqual(DailyChallengeCompletion.objects.filter(user=self.user).count(), 1)

    def test_fact_challenge_logs_the_fact_before_completing(self):
        targets = daily_targets(timezone.localdate())
        response = self.post_json(self.challenge_url, {"challenge_key": "learn-space-fact"})
        self.assertEqual(response.status_code, 201)
        self.assertTrue(
            LearningEvent.objects.filter(
                user=self.user, event_type="fact", entry_key=targets["learn-space-fact"]["key"]
            ).exists()
        )
        self.assertTrue(DAILY_FACTS)

    def test_quiz_challenge_requires_a_real_qualifying_attempt(self):
        QuizAttempt.objects.create(
            user=self.user, client_id="challenge-quiz-1", difficulty="beginner",
            score=60, correct_answers=3, total_questions=5,
        )
        self.assertEqual(
            self.post_json(self.challenge_url, {"challenge_key": "daily-quiz"}).status_code, 400
        )
        QuizAttempt.objects.create(
            user=self.user, client_id="challenge-quiz-2", difficulty="beginner",
            score=100, correct_answers=5, total_questions=5,
        )
        self.assertEqual(
            self.post_json(self.challenge_url, {"challenge_key": "daily-quiz"}).status_code, 201
        )

    def test_profile_exposes_real_gamification_progress(self):
        today = timezone.localdate()
        DailyChallengeCompletion.objects.create(
            user=self.user,
            challenge_date=today,
            challenge_key="daily-quiz",
            xp_awarded=0,
        )
        DailyChallengeCompletion.objects.create(
            user=self.user,
            challenge_date=today - timezone.timedelta(days=1),
            challenge_key="daily-quiz",
            xp_awarded=0,
        )
        profile = Profile.objects.get(user=self.user)
        data = self.client.get(self.profile_url).json()
        self.assertEqual(data["challenge_streak"], 2)
        self.assertEqual(data["next_level"], profile.level + 1)
        self.assertEqual(data["xp_to_next_level"], profile.xp_to_next_level)
        self.assertEqual(self.client.get(self.challenge_url).json()["streak"], 2)

    def test_study_actions_register_the_existing_daily_streak(self):
        profile = Profile.objects.get(user=self.user)
        yesterday = timezone.localdate() - timezone.timedelta(days=1)
        profile.last_active_date = yesterday
        profile.streak = 4
        profile.save(update_fields=["last_active_date", "streak"])
        self.post_json(self.events_url, {"event_type": "body", "entry_key": PLANET_IDS[0]})
        profile.refresh_from_db()
        self.assertEqual(profile.streak, 5)
        self.assertEqual(profile.last_active_date, timezone.localdate())

    def test_profile_and_analytics_use_only_saved_records(self):
        self.assertEqual(self.client.get(self.profile_url).json()["counts"]["planets"], 0)
        self.post_json(self.events_url, {"event_type": "body", "entry_key": PLANET_IDS[0]})
        QuizAttempt.objects.create(
            user=self.user, client_id="analytics-quiz-1", difficulty="beginner",
            score=80, correct_answers=4, total_questions=5,
        )
        profile = self.client.get(self.profile_url).json()
        self.assertEqual(profile["counts"]["planets"], 1)
        self.assertEqual(len(profile["studied_bodies"]), 1)
        analytics = self.client.get(self.analytics_url).json()
        self.assertEqual(analytics["totals"]["events"], 1)
        self.assertEqual(analytics["totals"]["quizzes"], 1)
        self.assertEqual(analytics["best_quiz"], 80)
        self.assertEqual(len(analytics["days"]), 7)

    def test_space_badges_are_seeded_and_progress_is_real(self):
        self.assertEqual(
            Achievement.objects.filter(code__in=[
                "first-discovery", "planet-explorer", "solar-system-master",
                "mission-expert", "quiz-champion", "space-traveler", "galaxy-explorer",
            ]).count(),
            7,
        )
        self.post_json(self.events_url, {"event_type": "body", "entry_key": PLANET_IDS[0]})
        badges = {item["code"]: item for item in self.client.get(self.badges_url).json()}
        self.assertTrue(badges["first-discovery"]["earned"])
        self.assertEqual(badges["first-discovery"]["current"], 1)
        self.assertFalse(badges["planet-explorer"]["earned"])
        self.assertTrue(UserAchievement.objects.filter(user=self.user, achievement__code="first-discovery").exists())

    @override_settings(TIME_ZONE="Asia/Tashkent")
    def test_challenge_date_uses_the_active_timezone(self):
        response = self.client.get(self.challenge_url)
        self.assertEqual(response.json()["date"], timezone.localdate().isoformat())


SAMPLE_FEED = """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:apod="https://science.nasa.gov/apod/"xmlns:media="http://search.yahoo.com/mrss/">
  <channel>
    <title>NASA Science</title>
    <link>https://science.nasa.gov</link>
    <lastBuildDate>Wed, 18 Nov 2026 06:44:57 +0000</lastBuildDate>
    <item>
      <title>Webb maps a distant galaxy</title>
      <link>https://science.nasa.gov/mission/webb/</link>
      <pubDate>Wed, 18 Nov 2026 05:05:00 +0000</pubDate>
      <description><![CDATA[<p>Webb revealed <strong>new detail</strong> in a distant galaxy.</p>]]></description>
    </item>
    <item>
      <title>Unsafe link</title>
      <link>javascript:alert(1)</link>
      <pubDate>Wed, 18 Nov 2026 04:00:00 +0000</pubDate>
      <description>Ignore this item.</description>
    </item>
  </channel>
</rss>
"""


class FakeFeedResponse(io.BytesIO):
    headers = {
        "ETag": '"nasa-etag"',
        "Last-Modified": "Wed, 18 Nov 2026 06:00:00 GMT",
    }

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
        return False


class ScienceFeedTests(TestCase):
    def setUp(self):
        cache.clear()

    def tearDown(self):
        cache.clear()

    def _live_feed(self):
        with patch(
            "space.external_data.urlopen",
            return_value=FakeFeedResponse(SAMPLE_FEED.encode("utf-8")),
        ):
            return get_science_feed()

    def test_live_feed_is_parsed_attributed_and_cached(self):
        with patch(
            "space.external_data.urlopen",
            return_value=FakeFeedResponse(SAMPLE_FEED.encode("utf-8")),
        ) as mocked:
            first = get_science_feed()
            second = get_science_feed()

        mocked.assert_called_once()
        self.assertEqual(first["status"], "live")
        self.assertEqual(second["status"], "cached")
        self.assertEqual(second["fetched_at"], first["fetched_at"])
        self.assertEqual(first["source"]["url"], "https://science.nasa.gov")
        self.assertEqual(first["published_at"], "2026-11-18T05:05:00Z")
        self.assertEqual(first["source_updated_at"], "2026-11-18T06:44:57Z")
        self.assertTrue(first["fetched_at"])
        self.assertEqual(len(first["items"]), 1)
        self.assertEqual(first["items"][0]["url"], "https://science.nasa.gov/mission/webb/")
        self.assertEqual(
            first["items"][0]["summary"],
            "Webb revealed new detail in a distant galaxy.",
        )

    def test_conditional_304_preserves_original_fetch_time(self):
        first = self._live_feed()
        record = cache.get(settings.SCIENCE_FEED_CACHE_KEY)
        record["cached_at"] = (
            timezone.now() - timezone.timedelta(hours=1)
        ).isoformat().replace("+00:00", "Z")
        cache.set(settings.SCIENCE_FEED_CACHE_KEY, record, 900)

        not_modified = HTTPError(
            settings.SCIENCE_FEED_URL,
            304,
            "Not Modified",
            {"ETag": '"nasa-etag"'},
            None,
        )
        with patch("space.external_data.urlopen", side_effect=not_modified):
            payload = get_science_feed()

        self.assertEqual(payload["status"], "cached")
        self.assertFalse(payload["stale"])
        self.assertEqual(payload["fetched_at"], first["fetched_at"])
        self.assertEqual(payload["published_at"], first["published_at"])

    def test_outage_uses_stale_cache_or_returns_honest_fallback(self):
        first = self._live_feed()
        record = cache.get(settings.SCIENCE_FEED_CACHE_KEY)
        record["cached_at"] = (
            timezone.now() - timezone.timedelta(hours=1)
        ).isoformat().replace("+00:00", "Z")
        cache.set(settings.SCIENCE_FEED_CACHE_KEY, record, 900)
        with patch("space.external_data.urlopen", side_effect=URLError("offline")):
            stale = get_science_feed()
        self.assertEqual(stale["status"], "cached")
        self.assertTrue(stale["stale"])
        self.assertEqual(stale["published_at"], first["published_at"])

        cache.clear()
        with patch("space.external_data.urlopen", side_effect=URLError("offline")):
            fallback = get_science_feed()
        self.assertEqual(fallback["status"], "fallback")
        self.assertIsNone(fallback["published_at"])
        self.assertIsNone(fallback["fetched_at"])
        self.assertEqual(fallback["items"], [])

    @override_settings(SCIENCE_FEED_ENABLED=False)
    def test_disabled_feed_never_uses_the_network(self):
        with patch("space.external_data.urlopen") as mocked:
            payload = get_science_feed()
        mocked.assert_not_called()
        self.assertEqual(payload["status"], "fallback")
        self.assertIsNone(payload["published_at"])

    def test_feed_endpoint_is_public_read_only_and_discoverable(self):
        self.client.logout()
        payload = {"status": "fallback", "items": [], "published_at": None}
        with patch("space.views.get_science_feed", return_value=payload):
            response = self.client.get(reverse("api:space:science-feed"))
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json(), payload)
            self.assertEqual(
                self.client.post(reverse("api:space:science-feed")).status_code, 405
            )
        root = self.client.get(reverse("api:root")).json()
        self.assertIn("science_feed", root["endpoints"])

    def test_all_extracted_messages_have_translations(self):
        locale = Path(settings.BASE_DIR) / "locale"
        source = json.loads((locale / "msgids.json").read_text(encoding="utf-8"))
        msgids = {item.get("msgid") or item.get("singular") for item in source}
        for filename in ("translations_uz.json", "translations_ru.json"):
            translations = json.loads((locale / filename).read_text(encoding="utf-8"))
            with self.subTest(filename=filename):
                self.assertTrue(msgids.issubset(translations))
