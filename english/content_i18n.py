"""Language-aware access to NOVA's static English content.

The Academy 1.0 content modules only carry English and Uzbek (``*_uz``)
text.  This module adds a third, fully additive Russian layer without
touching the source data or the database:

* ``locale/content_ru.json`` stores Russian translations keyed by the exact
  source string (or by ``word:<english>`` / ``template:<key>`` for the
  vocabulary bank).
* :func:`content_value` returns the value for the active language.
* :func:`localize` translates a single plain content string.

English and Uzbek behaviour is deliberately preserved byte-for-byte: the
Russian branch is the only new path.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from django.utils import translation

_CATALOG_PATH = Path(__file__).resolve().parent.parent / "locale" / "content_ru.json"
_OVERRIDES: dict[str, str] = {}


@lru_cache(maxsize=1)
def _catalog() -> dict[str, str]:
    data: dict[str, str] = {}
    if _CATALOG_PATH.exists():
        with _CATALOG_PATH.open(encoding="utf-8") as handle:
            data = {str(k): str(v) for k, v in json.load(handle).items() if v}
    data.update(_OVERRIDES)
    return data


def language() -> str:
    """Short language code for the active request, e.g. ``ru``."""
    return (translation.get_language() or "en").split("-")[0].lower()


def russian(source: str) -> str:
    """Return the Russian translation of a raw content string, if present."""
    if not isinstance(source, str) or not source:
        return ""
    return _catalog().get(source.strip(), "")


def catalog_text(key: str, default: str = "") -> str:
    """Return a named string from the Russian catalog, or ``default``."""
    return _catalog().get(key, default)


def localize(value):
    """Translate a plain content string for the active language."""
    if not isinstance(value, str) or not value:
        return value
    if language() == "ru":
        return russian(value) or value
    return value


def word_translation(word: dict) -> str:
    """Russian, Uzbek or source gloss for a vocabulary-bank row.

    English and Uzbek keep their historical behaviour (the ``translation``
    field holds the Uzbek gloss).  Russian uses the dedicated catalog keyed
    by the English headword so the English word stays visible as the item
    being taught.
    """
    if not word:
        return ""
    if language() == "ru":
        return _catalog().get("word:" + str(word.get("word", "")).lower(), "") or word.get("translation", "")
    return word.get("translation", "")


def word_example_translation(word: dict) -> str:
    """Russian translation of a vocabulary example sentence."""
    if not word:
        return ""
    if language() != "ru":
        return word.get("example_translation", "")
    key = "example:" + str(word.get("word", "")).lower()
    return _catalog().get(key, "") or _rendered_example(word)


def _rendered_example(word: dict) -> str:
    """Build a Russian example from the matching bank template and gloss."""
    from . import wordbank

    pos = word.get("part_of_speech", "")
    category = word.get("category", "")
    gloss = word_translation(word)
    template = (
        wordbank.TEMPLATES.get(category, {}).get(pos)
        or wordbank.DEFAULT_TEMPLATES.get(pos)
    )
    if not template:
        return word.get("example_translation", "")
    ru_template = _catalog().get("template:" + category + ":" + pos, "") or _catalog().get(
        "template:" + pos, ""
    )
    if not ru_template:
        return word.get("example_translation", "")
    article = "" if str(word.get("word", "")).endswith("~") else "a"
    english = template[0].replace("{a}", article)
    try:
        return ru_template.format(w=word.get("word", "").rstrip("~"), t=gloss, a=article)
    except (KeyError, IndexError):
        return word.get("example_translation", "")


def _russian_value(source: str) -> str:
    """Translation excluding catalog entries that map a string to itself."""
    found = russian(source)
    if found and found.strip() == source.strip():
        return ""
    return found


def content_value(item: dict, field: str) -> str:
    """Value of ``field`` for the active language.

    For Russian, the catalog is consulted with the English base value first
    and the Uzbek value second, so either source spelling can be translated.
    For Uzbek the historical ``field_uz`` preference is kept; for English the
    historical base value is returned.
    """
    if not item:
        return ""
    base = item.get(field, "")
    uz = item.get(field + "_uz", "")
    if language() == "ru":
        explicit_ru = item.get(field + "_ru", "")
        if isinstance(explicit_ru, str) and explicit_ru.strip():
            return explicit_ru
        for source in (base, uz):
            if isinstance(source, str) and source.strip():
                found = _russian_value(source)
                if found:
                    return found
        return base or uz or ""
    if language() == "uz":
        return uz or base or ""
    return base or ""


def add_catalog_translations(values: dict[str, str]) -> None:
    """Extend the in-process catalog (used by tests that inject data)."""
    _OVERRIDES.update(values)
    _catalog.cache_clear()


def reset_catalog_translations() -> None:
    """Remove any in-process translations injected by tests."""
    _OVERRIDES.clear()
    _catalog.cache_clear()
