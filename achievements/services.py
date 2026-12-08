"""Achievement evaluation and leaderboard ranking logic."""
from django.db.models import Count, Q

from accounts.models import Profile

from .models import Achievement, UserAchievement, achievement_counters

SORT_OPTIONS = ("score", "projects", "badges", "streak", "name")


def register_streak_activity(user):
    """Touch the existing daily streak before evaluating earned badges.

    Streaks stay in the single ``Profile`` ledger; this helper only calls the
    existing idempotent method so meaningful study actions count as activity.
    """
    if not user or not user.is_authenticated:
        return None
    profile, _created = Profile.objects.get_or_create(user=user)
    profile.register_activity()
    return profile


def achievement_progress(user, achievement, counters=None):
    counters = counters if counters is not None else achievement_counters(user)
    current = counters.get(achievement.criteria_type, 0)
    target = max(1, achievement.criteria_value)
    return min(current, target), target


def evaluate_achievements(user):
    """Award every newly satisfied badge, including chained XP rewards.

    Badges can reward XP or count toward other badges, so counters are read
    from the database after each pass until no new award is made (with a safety
    cap). This prevents stale profile caches from delaying chained awards.
    """
    if not user or not user.is_authenticated:
        return []
    earned_ids = set(
        UserAchievement.objects.filter(user=user).values_list("achievement_id", flat=True)
    )
    awarded = []
    achievements = list(
        Achievement.objects.filter(is_active=True, criteria_value__gte=1)
    )
    for _ in range(10):
        counters = achievement_counters(user)
        progress = False
        for achievement in achievements:
            if achievement.id in earned_ids:
                continue
            current = counters.get(achievement.criteria_type, 0)
            if current >= achievement.criteria_value:
                result = UserAchievement.award(user, achievement)
                if result:
                    earned_ids.add(achievement.id)
                    awarded.append(achievement)
                    progress = True
        if not progress:
            break
    if hasattr(user, "profile"):
        user.profile.refresh_from_db()
    return awarded


def _sort_key(user, sort):
    if sort == "projects":
        return user.project_count
    if sort == "badges":
        return user.badge_count
    if sort == "streak":
        return user.profile.streak
    if sort == "name":
        return user.username.lower()
    return user.profile.xp


def get_leaderboard(sort="score"):
    """Return annotated users with a 1-based rank.

    Sorting is intentionally performed in Python after annotation so that
    rank always matches the currently selected ordering. Equal primary values
    share a competition rank.
    """
    from accounts.models import Profile, User

    sort = sort if sort in SORT_OPTIONS else "score"
    users = list(
        User.objects.select_related("profile")
        .annotate(
            project_count=Count(
                "projects", filter=Q(projects__status="published"), distinct=True
            ),
            badge_count=Count(
                "user_achievements",
                filter=Q(user_achievements__achievement__is_active=True),
                distinct=True,
            ),
        )
        .filter(is_active=True)
    )

    # Users created without the profile signal must still appear in rankings.
    for user in users:
        if getattr(user, "profile", None) is None:
            profile, _ = Profile.objects.get_or_create(user=user)
            user.profile = profile

    reverse = sort != "name"
    users.sort(key=lambda user: (_sort_key(user, sort), user.username.lower()), reverse=reverse)

    entries = []
    previous_value = None
    current_rank = 0
    for index, user in enumerate(users, start=1):
        value = _sort_key(user, sort)
        if sort == "name" or previous_value is None or value != previous_value:
            current_rank = index
            previous_value = value
        entries.append(
            {
                "rank": current_rank,
                "user": user,
                "profile": user.profile,
                "score": user.profile.xp,
                "projects": user.project_count,
                "badges": user.badge_count,
                "streak": user.profile.streak,
            }
        )
    return entries


def get_rank(user):
    entries = get_leaderboard()
    for entry in entries:
        if entry["user"].id == user.id:
            return entry["rank"]
    return None
