"""Template helpers for language-aware NOVA English Academy content.

``content_display`` preserves the historical English/Uzbek rendering exactly
and only introduces the new Russian branch, so Academy 1.0 behaviour is
untouched.
"""
from django import template

from english.content_i18n import (
    language,
    localize,
    russian,
    word_example_translation,
    word_translation,
)

register = template.Library()


def _russian_text(value):
    """Catalog translation that is not an identity mapping of the source."""
    found = russian(value)
    if found and isinstance(value, str) and found.strip() == value.strip():
        return ""
    return found


@register.filter
def content_display(item, field):
    """Language-aware value of ``<field>`` on a static content dict."""
    if not item:
        return ""
    if language() == "ru":
        explicit_ru = item.get(field + "_ru", "")
        if explicit_ru:
            return explicit_ru
        base = item.get(field, "")
        uz = item.get(field + "_uz", "")
        return _russian_text(base) or _russian_text(uz) or base or uz or ""
    return item.get(field + "_uz") or item.get(field, "") or ""


@register.filter
def content_list(values):
    """Translate a list of plain content strings for the Russian UI."""
    if not values or language() != "ru":
        return values
    return [russian(value) or value for value in values]


_EXERCISE_TYPE_LABELS = {
    "en": {
        "multiple_choice": "Multiple choice",
        "true_false": "True or false",
        "fill_blanks": "Fill in the blank",
        "sentence_ordering": "Word order",
        "grammar_correction": "Correct the sentence",
        "translation": "Translation",
        "matching": "Matching",
        "vocabulary_test": "Vocabulary",
        "reading_comprehension": "Reading",
        "listening": "Listening",
        "writing_self": "Writing",
        "speaking_self": "Speaking",
        "practical": "Practice",
    },
    "uz": {
        "multiple_choice": "Tanlov",
        "true_false": "To'g'ri yoki noto'g'ri",
        "fill_blanks": "Bo'sh joyni to'ldirish",
        "sentence_ordering": "So'z tartibi",
        "grammar_correction": "Gapni tuzatish",
        "translation": "Tarjima",
        "matching": "Moslashtirish",
        "vocabulary_test": "Lug'at",
        "reading_comprehension": "O'qish",
        "listening": "Tinglash",
        "writing_self": "Yozish",
        "speaking_self": "Gapirish",
        "practical": "Amaliyot",
    },
    "ru": {
        "multiple_choice": "Выбор ответа",
        "true_false": "Верно или неверно",
        "fill_blanks": "Заполните пропуск",
        "sentence_ordering": "Порядок слов",
        "grammar_correction": "Исправьте предложение",
        "translation": "Перевод",
        "matching": "Соответствие",
        "vocabulary_test": "Лексика",
        "reading_comprehension": "Чтение",
        "listening": "Аудирование",
        "writing_self": "Письмо",
        "speaking_self": "Устная речь",
        "practical": "Практика",
    },
}


@register.filter
def exercise_type_label(value):
    """Human-readable, localized label for an exercise type."""
    key = str(value or "")
    return _EXERCISE_TYPE_LABELS.get(language(), _EXERCISE_TYPE_LABELS["en"]).get(
        key, key.replace("_", " ").title()
    )


@register.filter
def content_text(value):
    """Translate a plain content string when the active language is Russian."""
    return localize(value)


@register.filter
def vocab_gloss(word):
    return word_translation(word)


@register.filter
def vocab_example(word):
    return word_example_translation(word)
