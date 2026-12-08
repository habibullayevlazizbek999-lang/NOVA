"""Reusable, idempotent actions for the space-learning modules."""
from django.db import IntegrityError, transaction
from django.utils import timezone
from django.utils.translation import gettext

from accounts.models import ActivityType, Profile, log_activity

from .models import (
    XpGrant,
    DailyChallengeCompletion,
    LearningEvent,
    TourCompletion,
)

EVENT_XP = {
    LearningEvent.EventType.BODY: 5,
    LearningEvent.EventType.MISSION: 5,
    LearningEvent.EventType.GALAXY: 5,
    LearningEvent.EventType.ARTICLE: 4,
    LearningEvent.EventType.TOUR: 5,
    LearningEvent.EventType.FACT: 2,
}
TOUR_XP = 25
DAILY_CHALLENGE_XP = 15


def grant_xp(user, amount, reason_key):
    """Grant XP at most once for ``reason_key``; return True when granted."""
    amount = max(0, int(amount))
    if not amount:
        return False
    try:
        with transaction.atomic():
            XpGrant.objects.create(user=user, reason_key=reason_key, amount=amount)
            profile, _created = Profile.objects.get_or_create(user=user)
            profile.add_xp(amount)
    except IntegrityError:
        return False
    return True


def _refresh_badges(user):
    from achievements.services import evaluate_achievements

    return evaluate_achievements(user)


def _register_streak(user):
    from achievements.services import register_streak_activity

    return register_streak_activity(user)


def record_learning_event(user, event_type, entry_key, xp=None):
    """Save a study event and award first-time XP exactly once.

    The unique constraint permits one replay record per local day, while the
    XP ledger prevents a second grant when the same topic is revisited later.
    """
    if xp is None:
        xp = EVENT_XP.get(event_type, 0)
    with transaction.atomic():
        event, created = LearningEvent.objects.get_or_create(
            user=user,
            event_type=event_type,
            entry_key=entry_key,
            event_date=timezone.localdate(),
            defaults={"xp_awarded": 0},
        )
        if created:
            first_time = not (
                LearningEvent.objects.filter(
                    user=user, event_type=event_type, entry_key=entry_key
                )
                .exclude(pk=event.pk)
                .exists()
            )
            if first_time and xp and grant_xp(user, xp, f"learn:{event_type}:{entry_key}"):
                event.xp_awarded = xp
                event.save(update_fields=["xp_awarded"])
            log_activity(
                user,
                ActivityType.WORLD,
                gettext("Studied %(name)s") % {"name": entry_key},
                gettext("Saved a real learning event in your NOVA space profile."),
                reverse_space_hub(),
                event_type=event_type,
                entry_key=entry_key,
            )
            _register_streak(user)
            _refresh_badges(user)
    return event, created


def complete_tour(user, tour_id):
    """Save a tour completion; replays are logged but never paid twice."""
    with transaction.atomic():
        completion, created = TourCompletion.objects.get_or_create(
            user=user, tour_id=tour_id, defaults={"xp_awarded": 0}
        )
        if created and grant_xp(user, TOUR_XP, f"tour:{tour_id}"):
            completion.xp_awarded = TOUR_XP
            completion.save(update_fields=["xp_awarded"])
            log_activity(
                user,
                ActivityType.WORLD,
                gettext("Completed a guided space tour"),
                gettext("You reached the end of the Sun-to-Neptune route."),
                reverse_space_hub(),
                tour_id=tour_id,
            )
        record_learning_event(user, LearningEvent.EventType.TOUR, tour_id, xp=0)
        _register_streak(user)
        _refresh_badges(user)
    return completion, created


def complete_daily_challenge(user, challenge_key):
    """Create one dated completion per challenge and prevent repeat rewards."""
    with transaction.atomic():
        completion, created = DailyChallengeCompletion.objects.get_or_create(
            user=user,
            challenge_date=timezone.localdate(),
            challenge_key=challenge_key,
            defaults={"xp_awarded": 0},
        )
        if created:
            if grant_xp(
                user,
                DAILY_CHALLENGE_XP,
                f"challenge:{completion.challenge_date.isoformat()}:{challenge_key}",
            ):
                completion.xp_awarded = DAILY_CHALLENGE_XP
                completion.save(update_fields=["xp_awarded"])
            log_activity(
                user,
                ActivityType.WORLD,
                gettext("Completed a daily space challenge"),
                gettext("Today's exploration task is finished."),
                reverse_space_hub(),
                challenge_key=challenge_key,
            )
            _register_streak(user)
            _refresh_badges(user)
    return completion, created


def reverse_space_hub():
    """Late import keeps this module usable before URL configuration is ready."""
    from django.urls import reverse

    return reverse("core:space_hub")
