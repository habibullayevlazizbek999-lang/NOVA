"""API views for the seven personal and deep-space modules."""
from collections import Counter
from datetime import timedelta

from django.conf import settings
from django.db import IntegrityError
from django.db.models import Count
from django.urls import reverse
from django.utils import timezone, translation
from django.utils.translation import gettext
from rest_framework import status, viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from achievements.models import Achievement, QuizAttempt, UserAchievement, achievement_counters
from achievements.services import achievement_progress, get_rank
from accounts.models import UserActivity
from api.serializers import (
    ActivitySerializer,
    ProfileSerializer,
    QuizAttemptSerializer,
    UserAchievementSerializer,
)
from core.world_content import (
    BODY_IDS,
    COMPARISON_BODIES,
    DAILY_CHALLENGES,
    DAILY_FACTS,
    GALAXY_IDS,
    GALAXY_OBJECTS,
    MISSION_IDS,
    MISSIONS,
    PLANET_IDS,
    TOUR_IDS,
    TOUR_STOPS,
)

from .models import DailyChallengeCompletion, LearningEvent, LibraryItem, TourCompletion
from .serializers import (
    DailyChallengeCreateSerializer,
    LearningEventCreateSerializer,
    LibraryItemCreateSerializer,
    LibraryItemSerializer,
    LibraryItemUpdateSerializer,
    TourCompletionCreateSerializer,
)
from .external_data import get_science_feed
from .services import complete_daily_challenge, complete_tour, record_learning_event

STUDY_TARGETS = {"planets": len(PLANET_IDS), "missions": 5, "tours": 3, "galaxy": 5, "quizzes": 3, "challenges": 5}


class SpaceLanguageMixin:
    """Resolve language for language-neutral Space API endpoints.

    LocaleMiddleware forces the default language outside i18n URL prefixes.
    The Space Hub sends its page language as ``?lang=``; the language cookie
    is a fallback for clients that followed the language switcher.
    """

    def initial(self, request, *args, **kwargs):
        language = request.query_params.get("lang") or request.COOKIES.get(
            settings.LANGUAGE_COOKIE_NAME, ""
        )
        if language in dict(settings.LANGUAGES):
            translation.activate(language)
            request.LANGUAGE_CODE = language
        super().initial(request, *args, **kwargs)


def _body_label_key(entry_key):
    return next((body["nameKey"] for body in COMPARISON_BODIES if body["id"] == entry_key), entry_key)


def _tour_label_key(entry_key):
    return next((stop["nameKey"] for stop in TOUR_STOPS if stop["id"] == entry_key), entry_key)


def _fact_label_key(entry_key):
    return next((fact["textKey"] for fact in DAILY_FACTS if fact["id"] == entry_key), entry_key)


def label_for(event_type, entry_key):
    if event_type == LearningEvent.EventType.BODY:
        return {"label_key": _body_label_key(entry_key), "label": entry_key}
    if event_type == LearningEvent.EventType.MISSION:
        mission = next((item for item in MISSIONS if item["id"] == entry_key), None)
        return {"label_key": "", "label": mission["name"] if mission else entry_key}
    if event_type == LearningEvent.EventType.GALAXY:
        obj = next((item for item in GALAXY_OBJECTS if item["id"] == entry_key), None)
        return {"label_key": "", "label": obj["name"] if obj else entry_key}
    if event_type == LearningEvent.EventType.ARTICLE:
        return {"label_key": entry_key + "Title", "label": entry_key}
    if event_type == LearningEvent.EventType.TOUR:
        return {"label_key": _tour_label_key(entry_key), "label": entry_key}
    if event_type == LearningEvent.EventType.FACT:
        return {"label_key": _fact_label_key(entry_key), "label": entry_key}
    return {"label_key": "", "label": entry_key}


def daily_targets(today):
    seed = today.toordinal()
    mission = MISSIONS[seed % len(MISSION_IDS)]
    tour = TOUR_STOPS[seed % len(TOUR_IDS)]
    fact = DAILY_FACTS[seed % len(DAILY_FACTS)]
    return {
        "daily-quiz": {"key": "", "label": gettext("Solar System Quiz"), "label_key": ""},
        "discover-planet": {
            "key": PLANET_IDS[seed % len(PLANET_IDS)],
            "label": "",
            "label_key": _body_label_key(PLANET_IDS[seed % len(PLANET_IDS)]),
        },
        "explore-mission": {"key": mission["id"], "label": mission["name"], "label_key": ""},
        "learn-space-fact": {
            "key": fact["id"], "label": "", "label_key": _fact_label_key(fact["id"]),
            "fact_key": fact["textKey"],
        },
        "complete-space-tour": {
            "key": tour["id"], "label": "", "label_key": _tour_label_key(tour["id"]),
        },
    }


def challenge_streak(user):
    """Consecutive local days with a completed challenge, allowing today pending."""
    dates = set(
        DailyChallengeCompletion.objects.filter(user=user).values_list(
            "challenge_date", flat=True
        )
    )
    if not dates:
        return 0
    cursor = timezone.localdate()
    if cursor not in dates:
        cursor -= timedelta(days=1)
    streak = 0
    while cursor in dates:
        streak += 1
        cursor -= timedelta(days=1)
    return streak


CHALLENGE_EVENT_TYPES = {
    "discover-planet": LearningEvent.EventType.BODY,
    "explore-mission": LearningEvent.EventType.MISSION,
    "learn-space-fact": LearningEvent.EventType.FACT,
    "complete-space-tour": LearningEvent.EventType.TOUR,
}


def requirement_met(user, challenge_key, today, targets, events_today=None, quiz_passed=None):
    """Check one challenge, reusing precomputed per-day sets when available."""
    if challenge_key == "daily-quiz":
        if quiz_passed is not None:
            return quiz_passed
        return QuizAttempt.objects.filter(
            user=user, completed_at__date=today, score__gte=80
        ).exists()
    event_type = CHALLENGE_EVENT_TYPES.get(challenge_key)
    if not event_type:
        return False
    target_key = targets[challenge_key]["key"]
    if events_today is not None:
        return (event_type, target_key) in events_today
    return LearningEvent.objects.filter(
        user=user,
        event_date=today,
        event_type=event_type,
        entry_key=target_key,
    ).exists()


class ScienceFeedView(SpaceLanguageMixin, APIView):
    """Public, read-only NASA headlines with honest cache/fallback labelling."""

    permission_classes = [AllowAny]
    authentication_classes = []
    http_method_names = ["get", "head", "options"]

    def get(self, request):
        return Response(get_science_feed())


class SpaceProfileView(SpaceLanguageMixin, APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        profile, _created = ProfileSerializer.Meta.model.objects.get_or_create(user=user)
        events = LearningEvent.objects.filter(user=user)
        studied_bodies = list(
            events.filter(event_type=LearningEvent.EventType.BODY)
            .order_by().values_list("entry_key", flat=True).distinct()
        )
        studied_planets = [key for key in studied_bodies if key in set(PLANET_IDS)]
        quiz_difficulties = (
            QuizAttempt.objects.filter(user=user, score__gte=80)
            .order_by().values_list("difficulty", flat=True).distinct()
        )
        values = {
            "planets": len(studied_planets),
            "missions": events.filter(event_type=LearningEvent.EventType.MISSION)
            .order_by().values("entry_key").distinct().count(),
            "tours": TourCompletion.objects.filter(user=user).count(),
            "galaxy": events.filter(event_type=LearningEvent.EventType.GALAXY)
            .order_by().values("entry_key").distinct().count(),
            "quizzes": len(quiz_difficulties),
            "challenges": DailyChallengeCompletion.objects.filter(user=user).count(),
        }
        ratios = [min(values[key], target) / target for key, target in STUDY_TARGETS.items()]
        overall = round((sum(ratios) / len(ratios)) * 100)
        tours = TourCompletion.objects.filter(user=user)
        badges = UserAchievement.objects.filter(user=user).select_related("achievement")
        activity = UserActivity.objects.filter(user=user)[:6]
        return Response(
            {
                "profile": ProfileSerializer(profile, context={"request": request}).data,
                "rank": get_rank(user),
                "challenge_streak": challenge_streak(user),
                "xp_to_next_level": profile.xp_to_next_level,
                "next_level": profile.level + 1,
                "overall_progress": overall,
                "targets": STUDY_TARGETS,
                "counts": values,
                "studied_bodies": studied_bodies,
                "studied_planets": studied_planets,
                "completed_tours": [
                    {"tour_id": item.tour_id, "completed_at": item.completed_at, "xp_awarded": item.xp_awarded}
                    for item in tours
                ],
                "quiz_attempts": QuizAttemptSerializer(user.quiz_attempts.all()[:5], many=True).data,
                "badges": UserAchievementSerializer(badges, many=True).data,
                "recent_activity": ActivitySerializer(activity, many=True).data,
                "learning_events": events.count(),
                "saved_items": LibraryItem.objects.filter(user=user).count(),
            }
        )


class SpaceBadgesView(SpaceLanguageMixin, APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        counters = achievement_counters(user)
        earned = {
            item.achievement_id: item.awarded_at
            for item in UserAchievement.objects.filter(user=user)
        }
        payload = []
        for achievement in Achievement.objects.filter(is_active=True):
            current, target = achievement_progress(user, achievement, counters)
            payload.append(
                {
                    "id": achievement.id,
                    "code": achievement.code,
                    "name": achievement.display_name,
                    "description": achievement.display_description,
                    "icon": achievement.icon,
                    "tier": achievement.tier,
                    "criteria_type": achievement.criteria_type,
                    "current": current,
                    "target": target,
                    "earned": achievement.id in earned,
                    "awarded_at": earned.get(achievement.id),
                    "xp_reward": achievement.xp_reward,
                }
            )
        return Response(payload)


class SpaceAnalyticsView(SpaceLanguageMixin, APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        today = timezone.localdate()
        start = today - timedelta(days=6)
        days = [(start + timedelta(days=index)).isoformat() for index in range(7)]
        buckets = {
            day: {"date": day, "events": 0, "quizzes": 0, "tours": 0, "challenges": 0}
            for day in days
        }

        event_counts = (
            LearningEvent.objects.filter(user=user, event_date__range=(start, today))
            .values("event_date")
            .annotate(total=Count("id"))
            .values_list("event_date", "total")
        )
        for day, total in event_counts:
            key = day.isoformat()
            if key in buckets:
                buckets[key]["events"] += total

        quiz_counts = (
            QuizAttempt.objects.filter(user=user, completed_at__date__range=(start, today))
            .values("completed_at__date")
            .annotate(total=Count("id"))
            .values_list("completed_at__date", "total")
        )
        for day, total in quiz_counts:
            key = day.isoformat()
            if key in buckets:
                buckets[key]["quizzes"] += total

        tour_counts = (
            TourCompletion.objects.filter(user=user, completed_at__date__range=(start, today))
            .values("completed_at__date")
            .annotate(total=Count("id"))
            .values_list("completed_at__date", "total")
        )
        for day, total in tour_counts:
            key = day.isoformat()
            if key in buckets:
                buckets[key]["tours"] += total

        challenge_counts = (
            DailyChallengeCompletion.objects.filter(
                user=user, challenge_date__range=(start, today)
            )
            .values("challenge_date")
            .annotate(total=Count("id"))
            .values_list("challenge_date", "total")
        )
        for day, total in challenge_counts:
            key = day.isoformat()
            if key in buckets:
                buckets[key]["challenges"] += total

        topics = Counter(
            LearningEvent.objects.filter(user=user).values_list("event_type", "entry_key")
        )
        topic_payload = []
        for (event_type, entry_key), count in topics.most_common(8):
            label = label_for(event_type, entry_key)
            topic_payload.append(
                {
                    "event_type": event_type,
                    "entry_key": entry_key,
                    "label_key": label["label_key"],
                    "label": label["label"],
                    "count": count,
                }
            )
        best = QuizAttempt.objects.filter(user=user).order_by("-score", "-completed_at").first()
        return Response(
            {
                "days": [buckets[day] for day in days],
                "topics": topic_payload,
                "totals": {
                    "events": sum(topics.values()),
                    "quizzes": QuizAttempt.objects.filter(user=user).count(),
                    "tours": TourCompletion.objects.filter(user=user).count(),
                    "challenges": DailyChallengeCompletion.objects.filter(user=user).count(),
                },
                "best_quiz": best.score if best else None,
                "weekly_total": sum(
                    item["events"] + item["quizzes"] + item["tours"] + item["challenges"]
                    for item in buckets.values()
                ),
            }
        )


class DailyChallengeView(SpaceLanguageMixin, APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        today = timezone.localdate()
        targets = daily_targets(today)
        completed = set(
            DailyChallengeCompletion.objects.filter(user=user, challenge_date=today).values_list(
                "challenge_key", flat=True
            )
        )
        events_today = set(
            LearningEvent.objects.filter(user=user, event_date=today).values_list(
                "event_type", "entry_key"
            )
        )
        quiz_passed = QuizAttempt.objects.filter(
            user=user, completed_at__date=today, score__gte=80
        ).exists()
        payload = []
        for definition in DAILY_CHALLENGES:
            key = definition["id"]
            target = targets[key]
            item = dict(definition)
            item.update(
                {
                    "date": today.isoformat(),
                    "target_key": target["key"],
                    "target_label_key": target["label_key"],
                    "target_label": target["label"],
                    "fact_key": target.get("fact_key", ""),
                    "completed": key in completed,
                    "requirement_met": requirement_met(
                        user, key, today, targets, events_today, quiz_passed
                    ),
                }
            )
            payload.append(item)
        return Response(
            {
                "date": today.isoformat(),
                "streak": challenge_streak(user),
                "challenges": payload,
            }
        )

    def post(self, request):
        serializer = DailyChallengeCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        key = serializer.validated_data["challenge_key"]
        user = request.user
        today = timezone.localdate()
        targets = daily_targets(today)
        if key == "learn-space-fact":
            record_learning_event(
                user, LearningEvent.EventType.FACT, targets[key]["key"], xp=0
            )
        elif not requirement_met(user, key, today, targets):
            return Response(
                {"error": gettext("Finish the requirement first")},
                status=status.HTTP_400_BAD_REQUEST,
            )
        completion, created = complete_daily_challenge(user, key)
        return Response(
            {
                "challenge_key": key,
                "completed": True,
                "already_completed": not created,
                "xp_awarded": completion.xp_awarded,
                "date": today.isoformat(),
            },
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )


class LearningEventViewSet(SpaceLanguageMixin, viewsets.GenericViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = LearningEventCreateSerializer
    http_method_names = ["get", "post", "head", "options"]

    def get_queryset(self):
        queryset = LearningEvent.objects.filter(user=self.request.user)
        event_type = self.request.query_params.get("event_type")
        entry_key = self.request.query_params.get("entry_key")
        if event_type:
            queryset = queryset.filter(event_type=event_type)
        if entry_key:
            queryset = queryset.filter(entry_key=entry_key)
        return queryset

    def list(self, request):
        events = self.get_queryset()[:40]
        return Response(
            [
                {
                    "id": event.id,
                    "event_type": event.event_type,
                    "entry_key": event.entry_key,
                    "event_date": event.event_date,
                    "xp_awarded": event.xp_awarded,
                    "created_at": event.created_at,
                }
                for event in events
            ]
        )

    def create(self, request):
        serializer = LearningEventCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        event, created = record_learning_event(
            request.user,
            serializer.validated_data["event_type"],
            serializer.validated_data["entry_key"],
        )
        return Response(
            {
                "id": event.id,
                "event_type": event.event_type,
                "entry_key": event.entry_key,
                "event_date": event.event_date,
                "xp_awarded": event.xp_awarded,
                "already_recorded": not created,
            },
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )


class TourCompletionViewSet(SpaceLanguageMixin, viewsets.GenericViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = TourCompletionCreateSerializer
    http_method_names = ["get", "post", "head", "options"]

    def get_queryset(self):
        return TourCompletion.objects.filter(user=self.request.user)

    def list(self, request):
        return Response(
            [
                {
                    "tour_id": item.tour_id,
                    "completed_at": item.completed_at,
                    "xp_awarded": item.xp_awarded,
                }
                for item in self.get_queryset()
            ]
        )

    def create(self, request):
        serializer = TourCompletionCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        completion, created = complete_tour(request.user, serializer.validated_data["tour_id"])
        return Response(
            {
                "tour_id": completion.tour_id,
                "xp_awarded": completion.xp_awarded,
                "already_recorded": not created,
            },
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )


class LibraryItemViewSet(SpaceLanguageMixin, viewsets.GenericViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = LibraryItemSerializer
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]

    def get_queryset(self):
        queryset = LibraryItem.objects.filter(user=self.request.user)
        item_type = self.request.query_params.get("item_type")
        if item_type in dict(LibraryItem.ItemType.choices):
            queryset = queryset.filter(item_type=item_type)
        search = self.request.query_params.get("search") or self.request.query_params.get("q")
        if search:
            queryset = queryset.filter(
                models_q(search)
            )
        return queryset

    def list(self, request):
        return Response(LibraryItemSerializer(self.get_queryset(), many=True).data)

    def retrieve(self, request, pk=None):
        item = LibraryItem.objects.filter(pk=pk, user=request.user).first()
        if item is None:
            return Response({"error": gettext("Not found")}, status=status.HTTP_404_NOT_FOUND)
        return Response(LibraryItemSerializer(item).data)

    def create(self, request):
        serializer = LibraryItemCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        existing = LibraryItem.objects.filter(
            user=request.user, item_type=data["item_type"], item_key=data["item_key"]
        ).first()
        if existing:
            return Response(
                LibraryItemSerializer(existing).data, status=status.HTTP_200_OK
            )
        try:
            item = LibraryItem.objects.create(
                user=request.user,
                item_type=data["item_type"],
                item_key=data["item_key"],
                title=data["title"],
                note=data.get("note", ""),
            )
        except IntegrityError:
            item = LibraryItem.objects.get(
                user=request.user, item_type=data["item_type"], item_key=data["item_key"]
            )
            return Response(LibraryItemSerializer(item).data, status=status.HTTP_200_OK)
        return Response(LibraryItemSerializer(item).data, status=status.HTTP_201_CREATED)

    def partial_update(self, request, pk=None):
        item = LibraryItem.objects.filter(pk=pk, user=request.user).first()
        if item is None:
            return Response({"error": gettext("Not found")}, status=status.HTTP_404_NOT_FOUND)
        serializer = LibraryItemUpdateSerializer(instance=item, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        for field, value in serializer.validated_data.items():
            setattr(item, field, value)
        item.save()
        return Response(LibraryItemSerializer(item).data)

    def destroy(self, request, pk=None):
        item = LibraryItem.objects.filter(pk=pk, user=request.user).first()
        if item is None:
            return Response({"error": gettext("Not found")}, status=status.HTTP_404_NOT_FOUND)
        item.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


def models_q(search):
    from django.db.models import Q

    return Q(title__icontains=search) | Q(note__icontains=search) | Q(item_key__icontains=search)
