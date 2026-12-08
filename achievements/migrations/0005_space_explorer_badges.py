"""Seed the seven requested space-exploration badges."""
from django.db import migrations


SPACE_BADGES = (
    {
        "code": "first-discovery",
        "name": "First Discovery",
        "description": "Study your first celestial body.",
        "criteria_type": "space_discovery",
        "criteria_value": 1,
        "tier": "bronze",
        "xp_reward": 30,
        "sort_order": 100,
        "icon": "sparkle",
    },
    {
        "code": "planet-explorer",
        "name": "Planet Explorer",
        "description": "Study all eight major planets.",
        "criteria_type": "space_discovery",
        "criteria_value": 8,
        "tier": "silver",
        "xp_reward": 100,
        "sort_order": 101,
        "icon": "globe",
    },
    {
        "code": "solar-system-master",
        "name": "Solar System Master",
        "description": "Master planets, missions, tours and deep-space objects.",
        "criteria_type": "space_mastery",
        "criteria_value": 4,
        "tier": "platinum",
        "xp_reward": 250,
        "sort_order": 102,
        "icon": "trophy",
    },
    {
        "code": "mission-expert",
        "name": "Mission Expert",
        "description": "Explore five different space missions.",
        "criteria_type": "space_missions",
        "criteria_value": 5,
        "tier": "silver",
        "xp_reward": 90,
        "sort_order": 103,
        "icon": "rocket",
    },
    {
        "code": "quiz-champion",
        "name": "Quiz Champion",
        "description": "Score at least 80% on all three quiz difficulties.",
        "criteria_type": "quiz",
        "criteria_value": 3,
        "tier": "gold",
        "xp_reward": 180,
        "sort_order": 104,
        "icon": "trophy",
    },
    {
        "code": "space-traveler",
        "name": "Space Traveler",
        "description": "Complete three guided space tours.",
        "criteria_type": "space_tours",
        "criteria_value": 3,
        "tier": "silver",
        "xp_reward": 100,
        "sort_order": 105,
        "icon": "compass",
    },
    {
        "code": "galaxy-explorer",
        "name": "Galaxy Explorer",
        "description": "Study five deep-space objects in the Galaxy Explorer.",
        "criteria_type": "space_galaxy",
        "criteria_value": 5,
        "tier": "gold",
        "xp_reward": 160,
        "sort_order": 106,
        "icon": "stars",
    },
)


def seed_badges(apps, schema_editor):
    Achievement = apps.get_model("achievements", "Achievement")
    for badge in SPACE_BADGES:
        Achievement.objects.get_or_create(
            code=badge["code"],
            defaults={
                "name": badge["name"],
                "description": badge["description"],
                "icon": badge["icon"],
                "tier": badge["tier"],
                "criteria_type": badge["criteria_type"],
                "criteria_value": badge["criteria_value"],
                "xp_reward": badge["xp_reward"],
                "is_active": True,
                "sort_order": badge["sort_order"],
            },
        )


def remove_badges(apps, schema_editor):
    Achievement = apps.get_model("achievements", "Achievement")
    Achievement.objects.filter(code__in=[badge["code"] for badge in SPACE_BADGES]).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("achievements", "0004_seed_quiz_badges"),
    ]

    operations = [
        migrations.RunPython(seed_badges, remove_badges),
    ]
