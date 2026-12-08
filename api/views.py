"""REST API views — all private endpoints require authentication."""
from django.conf import settings
from django.db import IntegrityError, transaction
from django.db.models import Count
from django.urls import reverse
from django.utils.translation import gettext
from rest_framework import generics, status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import ActivityType, Profile, UserActivity, log_activity
from achievements.models import Achievement, QuizAttempt, UserAchievement
from achievements.services import evaluate_achievements, get_leaderboard, register_streak_activity
from ai_assistant.chat import ConversationAccessError, rate_limited, send_message
from ai_assistant.models import Conversation
from ai_assistant.services import AIConfigurationError, AIProviderError, is_configured
from projects.models import Category, Project

from .serializers import (
    AchievementSerializer,
    ActivitySerializer,
    CategorySerializer,
    ChatInputSerializer,
    ConversationDetailSerializer,
    ConversationListSerializer,
    ConversationTitleSerializer,
    LeaderboardSerializer,
    ProfileSerializer,
    ProjectSerializer,
    QuizAttemptCreateSerializer,
    QuizAttemptSerializer,
    UserAchievementSerializer,
)

LEADERBOARD_SORTS = {"score", "projects", "badges", "streak", "name"}


class APIRootView(APIView):
    """Discoverable API index."""

    def get(self, request):
        return Response(
            {
                "name": "NOVA API",
                "version": "v1",
                "ai_configured": is_configured(),
                "endpoints": {
                    "projects": "/api/v1/projects/",
                    "categories": "/api/v1/categories/",
                    "profiles": "/api/v1/profiles/",
                    "achievements": "/api/v1/achievements/",
                    "leaderboard": "/api/v1/leaderboard/",
                    "platform_stats": "/api/v1/stats/",
                    "me": "/api/v1/me/ (auth)",
                    "activities": "/api/v1/activities/ (auth)",
                    "badges": "/api/v1/my-badges/ (auth)",
                    "conversations": "/api/v1/conversations/ (auth)",
                    "chat": "/api/v1/chat/ (auth, POST)",
                    "quiz_attempts": "/api/v1/quiz/attempts/ (auth, GET, POST)",
                    "space_profile": "/api/v1/space/profile/ (auth)",
                    "space_badges": "/api/v1/space/badges/ (auth)",
                    "space_library": "/api/v1/space/library/ (auth, GET, POST)",
                    "space_learning_events": "/api/v1/space/learning-events/ (auth, GET, POST)",
                    "space_tours": "/api/v1/space/tour-completions/ (auth, GET, POST)",
                    "space_daily_challenges": "/api/v1/space/daily-challenges/ (auth, GET, POST)",
                    "space_analytics": "/api/v1/space/analytics/ (auth)",
                    "science_feed": "/api/v1/space/science-feed/ (public)",
                },
            }
        )


class PlatformStatsView(APIView):
    """Public, read-only platform counters."""

    def get(self, request):
        from django.contrib.auth import get_user_model

        return Response(
            {
                "projects": Project.objects.filter(status="published").count(),
                "explorers": get_user_model().objects.count(),
                "achievements": Achievement.objects.count(),
                "badges_awarded": UserAchievement.objects.count(),
            }
        )


class ProjectViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ProjectSerializer
    search_fields = ["title", "summary", "tags", "category__name"]
    ordering_fields = ["created_at", "views", "title"]
    ordering = ["-created_at"]

    def get_queryset(self):
        queryset = (
            Project.objects.filter(status="published")
            .select_related("owner", "category")
            .annotate(like_count=Count("likes", distinct=True))
        )
        category = self.request.query_params.get("category")
        if category:
            queryset = queryset.filter(category__slug=category)
        return queryset


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class ProfileViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Profile.objects.select_related("user").all()
    serializer_class = ProfileSerializer
    search_fields = ["user__username", "headline", "location"]
    ordering_fields = ["xp", "streak", "user__username"]
    ordering = ["-xp"]


class MeView(APIView):
    """The signed-in member's profile."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        profile, _ = Profile.objects.get_or_create(user=request.user)
        return Response(ProfileSerializer(profile, context={"request": request}).data)


class ActivityViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ActivitySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return UserActivity.objects.filter(user=self.request.user).select_related("user")


class AchievementViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Achievement.objects.filter(is_active=True)
    serializer_class = AchievementSerializer


class MyBadgesView(generics.ListAPIView):
    serializer_class = UserAchievementSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return UserAchievement.objects.filter(user=self.request.user).select_related("achievement")


class LeaderboardView(APIView):
    """Ranked members, sortable with ?sort=score|projects|badges|streak|name."""

    def get(self, request):
        sort = request.query_params.get("sort", "score")
        if sort not in LEADERBOARD_SORTS:
            return Response(
                {"error": gettext("Invalid leaderboard sort option.")},
                status=status.HTTP_400_BAD_REQUEST,
            )
        entries = get_leaderboard(sort)
        payload = [
            {
                "rank": entry["rank"],
                "username": entry["user"].username,
                "display_name": entry["profile"].display_name,
                "score": entry["score"],
                "level": entry["profile"].level,
                "projects": entry["projects"],
                "badges": entry["badges"],
                "streak": entry["streak"],
                "initials": entry["profile"].initials,
            }
            for entry in entries
        ]
        return Response(LeaderboardSerializer(payload, many=True).data)


class ConversationViewSet(viewsets.ModelViewSet):
    """Only conversations owned by the authenticated user are reachable."""

    serializer_class = ConversationListSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]

    def get_queryset(self):
        return (
            Conversation.objects.filter(user=self.request.user)
            .prefetch_related("messages")
            .annotate(message_count=Count("messages"))
            .order_by("-updated_at")
        )

    def get_serializer_class(self):
        if self.action == "retrieve":
            return ConversationDetailSerializer
        if self.action in {"update", "partial_update"}:
            return ConversationTitleSerializer
        return ConversationListSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user, model=settings.AI_MODEL)


class ChatView(APIView):
    """Use the real provider seam, currently disabled in this build."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChatInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        if rate_limited(request.user):
            return Response(
                {"error": gettext("Message rate limit reached.")},
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )

        conversation = None
        if data.get("conversation_id"):
            conversation = Conversation.objects.filter(
                pk=data["conversation_id"], user=request.user
            ).first()
            if conversation is None:
                return Response(
                    {"error": gettext("Conversation not found.")},
                    status=status.HTTP_404_NOT_FOUND,
                )

        try:
            conversation, assistant, usage = send_message(
                request.user, data["message"], conversation
            )
        except AIConfigurationError as exc:
            return Response(
                {
                    "code": "ai_not_configured",
                    "error": str(exc),
                    "message": gettext("No AI credentials are configured on this server."),
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        except ConversationAccessError as exc:
            return Response({"error": str(exc)}, status=status.HTTP_403_FORBIDDEN)
        except AIProviderError as exc:
            return Response(
                {"code": exc.code, "error": str(exc)}, status=exc.status
            )
        log_activity(
            request.user,
            ActivityType.AI,
            gettext("AI Studio exchange"),
            gettext("Sent a message via the API in “%(title)s”")
            % {"title": conversation.title[:60]},
            f"{reverse('ai_assistant:studio')}?c={conversation.id}",
        )
        register_streak_activity(request.user)
        evaluate_achievements(request.user)
        return Response(
            {
                "conversation_id": conversation.id,
                "message_id": assistant.id,
                "reply": assistant.content,
                "usage": usage,
            },
            status=status.HTTP_201_CREATED,
        )


class QuizAttemptView(APIView):
    """Saved Solar System quiz results. Never accepts demo or anonymous data."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        attempts = QuizAttempt.objects.filter(user=request.user)[:8]
        return Response(QuizAttemptSerializer(attempts, many=True).data)

    def post(self, request):
        serializer = QuizAttemptCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        xp_award = max(0, data["score"] // 10)
        if data["score"] >= 80:
            xp_award += {
                QuizAttempt.Difficulty.BEGINNER: 0,
                QuizAttempt.Difficulty.INTERMEDIATE: 8,
                QuizAttempt.Difficulty.ADVANCED: 16,
            }[data["difficulty"]]

        awarded = []
        try:
            with transaction.atomic():
                attempt, created = QuizAttempt.objects.get_or_create(
                    user=request.user,
                    client_id=data["client_id"],
                    defaults={
                        "difficulty": data["difficulty"],
                        "score": data["score"],
                        "correct_answers": data["correct_answers"],
                        "total_questions": data["total_questions"],
                        "duration_seconds": data["duration_seconds"],
                        "answers": data["normalized_answers"],
                        "xp_awarded": xp_award,
                    },
                )
                if created:
                    profile, _created = Profile.objects.get_or_create(user=request.user)
                    register_streak_activity(request.user)
                    profile.refresh_from_db(fields=["streak", "longest_streak", "last_active_date"])
                    profile.add_xp(xp_award)
                    log_activity(
                        request.user,
                        ActivityType.WORLD,
                        gettext("Solar System quiz completed"),
                        gettext("Scored %(score)s%% on %(difficulty)s")
                        % {
                            "score": data["score"],
                            "difficulty": attempt.get_difficulty_display(),
                        },
                        reverse("core:world"),
                        quiz_score=data["score"],
                        difficulty=data["difficulty"],
                    )
                    awarded = evaluate_achievements(request.user)
        except IntegrityError:
            attempt = QuizAttempt.objects.get(
                user=request.user, client_id=data["client_id"]
            )
            created = False

        payload = QuizAttemptSerializer(attempt).data
        payload.update(
            {
                "already_saved": not created,
                "awarded_badges": [
                    {"code": badge.code, "name": badge.display_name} for badge in awarded
                ],
            }
        )
        return Response(payload, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)

