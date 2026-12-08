from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

app_name = "space"

router = DefaultRouter()
router.register("library", views.LibraryItemViewSet, basename="library")
router.register("learning-events", views.LearningEventViewSet, basename="learning-event")
router.register("tour-completions", views.TourCompletionViewSet, basename="tour-completion")

urlpatterns = [
    path("science-feed/", views.ScienceFeedView.as_view(), name="science-feed"),
    path("profile/", views.SpaceProfileView.as_view(), name="profile"),
    path("badges/", views.SpaceBadgesView.as_view(), name="badges"),
    path("analytics/", views.SpaceAnalyticsView.as_view(), name="analytics"),
    path("daily-challenges/", views.DailyChallengeView.as_view(), name="daily-challenges"),
    path("", include(router.urls)),
]
