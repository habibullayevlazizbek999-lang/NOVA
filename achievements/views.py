from django.shortcuts import render

from .models import Achievement, UserAchievement
from .services import get_leaderboard


def leaderboard(request):
    sort = request.GET.get("sort", "score")
    if sort not in {"score", "projects", "badges", "streak", "name"}:
        sort = "score"
    entries = get_leaderboard(sort)
    top_three = entries[:3]
    earned_ids = set(
        UserAchievement.objects.filter(user=request.user).values_list("achievement_id", flat=True)
    ) if request.user.is_authenticated else set()
    return render(
        request,
        "achievements/leaderboard.html",
        {
            "entries": entries,
            "top_three": top_three,
            "sort": sort,
            "achievements": Achievement.objects.filter(is_active=True),
            "earned_ids": earned_ids,
            "my_awards": (
                UserAchievement.objects.filter(user=request.user).select_related("achievement")
                if request.user.is_authenticated
                else []
            ),
        },
    )
