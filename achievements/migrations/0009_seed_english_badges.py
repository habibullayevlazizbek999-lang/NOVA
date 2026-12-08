"""Seed badges for the NOVA English Academy."""
from django.db import migrations


ENGLISH_BADGES = (
    {
        "code": "english-first-lesson",
        "name": "First English Lesson",
        "description": "Complete your first NOVA English Academy lesson.",
        "criteria_type": "english_lessons",
        "criteria_value": 1,
        "tier": "bronze",
        "xp_reward": 30,
        "sort_order": 110,
        "icon": "sparkle",
    },
    {
        "code": "english-grammar-explorer",
        "name": "Grammar Explorer",
        "description": "Complete five English grammar lessons.",
        "criteria_type": "english_grammar",
        "criteria_value": 5,
        "tier": "silver",
        "xp_reward": 80,
        "sort_order": 111,
        "icon": "book",
    },
    {
        "code": "english-vocabulary-builder",
        "name": "Vocabulary Builder",
        "description": "Move twenty English words to the learned status.",
        "criteria_type": "english_vocab",
        "criteria_value": 20,
        "tier": "silver",
        "xp_reward": 90,
        "sort_order": 112,
        "icon": "globe",
    },
    {
        "code": "english-seven-day-streak",
        "name": "Seven-Day Streak",
        "description": "Keep a seven-day English learning streak.",
        "criteria_type": "streak",
        "criteria_value": 7,
        "tier": "gold",
        "xp_reward": 120,
        "sort_order": 113,
        "icon": "flame",
    },
    {
        "code": "english-reading-master",
        "name": "Reading Master",
        "description": "Complete five English reading lessons.",
        "criteria_type": "english_reading",
        "criteria_value": 5,
        "tier": "silver",
        "xp_reward": 80,
        "sort_order": 114,
        "icon": "book",
    },
    {
        "code": "english-writing-progress",
        "name": "Writing Progress",
        "description": "Save five English writing self-assessments.",
        "criteria_type": "english_writing",
        "criteria_value": 5,
        "tier": "silver",
        "xp_reward": 90,
        "sort_order": 115,
        "icon": "pen",
    },
    {
        "code": "english-academy-graduate",
        "name": "English Academy Graduate",
        "description": "Complete all sixty NOVA English Academy lessons.",
        "criteria_type": "english_graduate",
        "criteria_value": 60,
        "tier": "platinum",
        "xp_reward": 300,
        "sort_order": 116,
        "icon": "trophy",
    },
)


def seed_badges(apps, schema_editor):
    Achievement = apps.get_model("achievements", "Achievement")
    for badge in ENGLISH_BADGES:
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
    Achievement.objects.filter(code__in=[badge["code"] for badge in ENGLISH_BADGES]).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("achievements", "0008_alter_achievement_criteria_type"),
    ]

    operations = [
        migrations.RunPython(seed_badges, remove_badges),
    ]
