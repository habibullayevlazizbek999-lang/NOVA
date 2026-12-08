"""Translated presentation copy for every achievement.

The database keeps stable English seed values so IDs, awards and progress are
never rewritten. These canonical English strings are gettext msgids: the lazy
translations resolve against the language active for each request.
"""
from django.utils.translation import gettext_lazy as _

# code: (name msgid, description msgid)
ACHIEVEMENT_COPY = {
    "first-light": (
        _("First Light"),
        _("Earn your first 100 XP on NOVA."),
    ),
    "architect": (
        _("Architect"),
        _("Publish your first project."),
    ),
    "archivist": (
        _("Archivist"),
        _("Publish five projects."),
    ),
    "conversation-starter": (
        _("First Contact"),
        _("Start an AI Studio conversation."),
    ),
    "deep-thinker": (
        _("Deep Thinker"),
        _("Exchange 25 messages in AI Studio."),
    ),
    "momentum": (
        _("Momentum"),
        _("Keep a 3-day activity streak."),
    ),
    "curator": (
        _("Curator"),
        _("Earn three achievement badges."),
    ),
    "luminous": (
        _("Luminous"),
        _("Reach 1,000 XP."),
    ),
    "solar-quiz-rookie": (
        _("Solar Quiz Rookie"),
        _("Score at least 80% on any difficulty."),
    ),
    "orbital-analyst": (
        _("Orbital Analyst"),
        _("Score at least 80% on two quiz difficulties."),
    ),
    "cosmic-scholar": (
        _("Cosmic Scholar"),
        _("Score at least 80% on all three quiz difficulties."),
    ),
    "first-discovery": (
        _("First Discovery"),
        _("Study your first celestial body."),
    ),
    "planet-explorer": (
        _("Planet Explorer"),
        _("Study all eight major planets."),
    ),
    "solar-system-master": (
        _("Solar System Master"),
        _("Master planets, missions, tours and deep-space objects."),
    ),
    "mission-expert": (
        _("Mission Expert"),
        _("Explore five different space missions."),
    ),
    "quiz-champion": (
        _("Quiz Champion"),
        _("Score at least 80% on all three quiz difficulties."),
    ),
    "space-traveler": (
        _("Space Traveler"),
        _("Complete three guided space tours."),
    ),
    "galaxy-explorer": (
        _("Galaxy Explorer"),
        _("Study five deep-space objects in the Galaxy Explorer."),
    ),
    "english-first-lesson": (
        _("First English Lesson"),
        _("Complete your first NOVA English Academy lesson."),
    ),
    "english-grammar-explorer": (
        _("Grammar Explorer"),
        _("Complete five English grammar lessons."),
    ),
    "english-vocabulary-builder": (
        _("Vocabulary Builder"),
        _("Move twenty English words to the learned status."),
    ),
    "english-seven-day-streak": (
        _("Seven-Day Streak"),
        _("Keep a seven-day English learning streak."),
    ),
    "english-reading-master": (
        _("Reading Master"),
        _("Complete five English reading lessons."),
    ),
    "english-writing-progress": (
        _("Writing Progress"),
        _("Save five English writing self-assessments."),
    ),
    "english-academy-graduate": (
        _("English Academy Graduate"),
        _("Complete all sixty NOVA English Academy lessons."),
    ),
}


def achievement_copy():
    """Return ``{code: (name, description)}`` in the active language."""
    return {
        code: (str(name), str(description))
        for code, (name, description) in ACHIEVEMENT_COPY.items()
    }


def translated_name(achievement):
    """Return the full title for ``achievement`` in the active language."""
    entry = ACHIEVEMENT_COPY.get(achievement.code)
    return str(entry[0]) if entry else achievement.name


def translated_description(achievement):
    """Return the full description for ``achievement`` in the active language."""
    entry = ACHIEVEMENT_COPY.get(achievement.code)
    return str(entry[1]) if entry else achievement.description
