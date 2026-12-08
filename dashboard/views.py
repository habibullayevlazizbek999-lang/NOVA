"""Personalised member dashboard."""
from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.db.models.functions import TruncDate
from django.shortcuts import render
from django.utils import timezone
from django.utils.formats import date_format

from accounts.models import ActivityType
from achievements.models import Achievement, UserAchievement, achievement_counters
from achievements.services import achievement_progress, evaluate_achievements, get_rank


@login_required
def index(request):
    user = request.user
    evaluate_achievements(user)
    profile = user.profile
    profile.refresh_from_db()

    seven_days = []
    today = timezone.localdate()
    start = today - timedelta(days=6)
    daily_counts = dict(
        user.activities.filter(created_at__date__range=(start, today))
        .annotate(day=TruncDate("created_at"))
        .values("day")
        .annotate(total=Count("id"))
        .values_list("day", "total")
    )
    for offset in range(6, -1, -1):
        day = today - timedelta(days=offset)
        count = daily_counts.get(day, 0)
        seven_days.append(
            {
                "label": date_format(day, "D"),
                "count": count,
                "active": offset == 0,
            }
        )
    max_count = max((item["count"] for item in seven_days), default=1) or 1
    for item in seven_days:
        item["height"] = max(8, round((item["count"] / max_count) * 100)) if item["count"] else 0

    earned_ids = set(
        UserAchievement.objects.filter(
            user=user, achievement__is_active=True
        ).values_list("achievement_id", flat=True)
    )
    counters = achievement_counters(user)
    candidates = []
    for achievement in Achievement.objects.filter(is_active=True, criteria_value__gte=1).exclude(
        id__in=earned_ids
    ):
        current, target = achievement_progress(user, achievement, counters)
        percent = round((current / target) * 100) if target else 0
        candidates.append(
            {
                "achievement": achievement,
                "current": current,
                "target": target,
                "percent": percent,
            }
        )
    next_badges = sorted(
        candidates,
        key=lambda item: (-item["percent"], item["achievement"].sort_order),
    )[:3]

    activity_labels = dict(ActivityType.choices)
    breakdown = []
    for row in user.activities.values("activity_type").annotate(total=Count("id")).order_by("-total"):
        label = activity_labels.get(row["activity_type"], row["activity_type"])
        breakdown.append(
            {
                "label": str(label),
                "count": row["total"],
            }
        )

    context = {
        "profile": profile,
        "rank": get_rank(user),
        "project_count": user.projects.filter(status="published").count(),
        "conversation_count": user.conversations.count(),
        "message_count": user.messages.count(),
        "badge_count": len(earned_ids),
        "activities": user.activities.select_related("user")[:8],
        "projects": user.projects.filter(status="published").select_related("category")[:4],
        "badges": UserAchievement.objects.filter(user=user).select_related("achievement")[:6],
        "next_badges": next_badges,
        "activity_chart": seven_days,
        "activity_breakdown": breakdown,
        "has_active_achievements": Achievement.objects.filter(is_active=True).exists(),
    }
    return render(request, "dashboard/index.html", context)
