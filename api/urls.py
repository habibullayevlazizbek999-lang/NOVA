from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

app_name = "api"

router = DefaultRouter()
router.register("projects", views.ProjectViewSet, basename="project")
router.register("categories", views.CategoryViewSet, basename="category")
router.register("profiles", views.ProfileViewSet, basename="profile")
router.register("activities", views.ActivityViewSet, basename="activity")
router.register("achievements", views.AchievementViewSet, basename="achievement")
router.register("conversations", views.ConversationViewSet, basename="conversation")

urlpatterns = [
    path("", views.APIRootView.as_view(), name="root"),
    path("stats/", views.PlatformStatsView.as_view(), name="stats"),
    path("me/", views.MeView.as_view(), name="me"),
    path("my-badges/", views.MyBadgesView.as_view(), name="my-badges"),
    path("leaderboard/", views.LeaderboardView.as_view(), name="leaderboard"),
    path("chat/", views.ChatView.as_view(), name="chat"),
    path("quiz/attempts/", views.QuizAttemptView.as_view(), name="quiz-attempts"),
    path("space/", include("space.urls")),
    path("", include(router.urls)),
]
