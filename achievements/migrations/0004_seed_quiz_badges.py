"""Seed badges that recognise mastery across quiz difficulties."""
from django.db import migrations


QUIZ_BADGES = (
    {
        "code": "solar-quiz-rookie",
        "name": "Solar Quiz Rookie",
        "description": "Score at least 80% on any difficulty.",
        "tier": "bronze",
        "criteria_value": 1,
        "xp_reward": 40,
        "sort_order": 90,
    },
    {
        "code": "orbital-analyst",
        "name": "Orbital Analyst",
        "description": "Score at least 80% on two quiz difficulties.",
        "tier": "silver",
        "criteria_value": 2,
        "xp_reward": 90,
        "sort_order": 91,
    },
    {
        "code": "cosmic-scholar",
        "name": "Cosmic Scholar",
        "description": "Score at least 80% on all three quiz difficulties.",
        "tier": "gold",
        "criteria_value": 3,
        "xp_reward": 160,
        "sort_order": 92,
    },
)


def seed_badges(apps, schema_editor):
    Achievement = apps.get_model("achievements", "Achievement")
    for badge in QUIZ_BADGES:
        Achievement.objects.get_or_create(
            code=badge["code"],
            defaults={
                "name": badge["name"],
                "description": badge["description"],
                "icon": "trophy",
                "tier": badge["tier"],
                "criteria_type": "quiz",
                "criteria_value": badge["criteria_value"],
                "xp_reward": badge["xp_reward"],
                "is_active": True,
                "sort_order": badge["sort_order"],
            },
        )


def remove_badges(apps, schema_editor):
    Achievement = apps.get_model("achievements", "Achievement")
    Achievement.objects.filter(code__in=[badge["code"] for badge in QUIZ_BADGES]).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("achievements", "0003_alter_achievement_criteria_type_quizattempt"),
    ]

    operations = [
        migrations.RunPython(seed_badges, remove_badges),
    ]
