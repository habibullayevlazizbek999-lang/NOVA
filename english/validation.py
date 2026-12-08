"""Server-side validation for English Academy exercises.

Objective answers are never trusted from the browser. Self-assessed writing and
speaking tasks are deliberately excluded: they use model answers and checklists
without pretending that automated AI evaluation exists.
"""
from __future__ import annotations

import re

OBJECTIVE_TYPES = {
    "multiple_choice",
    "fill_blanks",
    "sentence_ordering",
    "translation",
    "true_false",
    "matching",
    "reading_comprehension",
    "grammar_correction",
    "vocabulary_test",
}
SELF_TYPES = {"writing_self", "speaking_self"}
ANSWER_FIELDS = {"answer", "acceptable", "feedback_correct", "feedback_incorrect"}


def _lower(value):
    if isinstance(value, bool):
        return value
    if isinstance(value, (list, tuple)):
        return [_lower(item) for item in value]
    if isinstance(value, dict):
        return {str(key): _lower(item) for key, item in value.items()}
    return str(value).strip().lower().replace("’", "'").replace("‘", "'")


def _words(value):
    text = str(value).lower().replace("’", "'").replace("‘", "'")
    text = re.sub(r"[^a-z0-9'\s]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _as_bool(value):
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in {"true", "1", "yes", "on", "correct"}


def _order_values(value):
    if not isinstance(value, (list, tuple)):
        return []
    result = []
    for item in value:
        if isinstance(item, dict):
            item = item.get("value", item.get("id", ""))
        result.append(str(item))
    return result


def _text_matches(submitted, answers):
    candidate = _words(submitted)
    if not candidate:
        return False
    for answer in answers:
        if _words(answer) == candidate:
            return True
    return False


def validate_answer(exercise, submitted):
    """Return ``(is_correct, feedback, score, normalized_submission)``."""
    kind = exercise["type"]
    submitted = submitted or {}
    if not isinstance(submitted, dict):
        submitted = {"answer": submitted}
    if kind not in OBJECTIVE_TYPES:
        return False, "", 0, submitted

    answer = exercise.get("answer")
    acceptable = exercise.get("acceptable") or []
    if not isinstance(acceptable, (list, tuple)):
        acceptable = [acceptable]
    choices = [answer] + [item for item in acceptable if item not in (None, "")]

    if kind in {"multiple_choice", "vocabulary_test", "reading_comprehension"}:
        chosen = submitted.get("answer")
        correct = _lower(chosen) == _lower(answer)
    elif kind == "true_false":
        correct = _as_bool(submitted.get("answer")) == _as_bool(answer)
    elif kind == "matching":
        chosen = submitted.get("answer")
        correct = isinstance(chosen, dict) and _lower(chosen) == _lower(answer or {})
    elif kind == "sentence_ordering":
        correct = _lower(_order_values(submitted.get("answer"))) == _lower(answer or [])
    elif kind in {"fill_blanks", "translation", "grammar_correction"}:
        chosen = submitted.get("answer")
        if isinstance(chosen, list) and isinstance(answer, list):
            correct = len(chosen) == len(answer) and all(
                _text_matches(item, [expected])
                for item, expected in zip(chosen, answer)
            )
        else:
            correct = _text_matches(chosen, choices)
    else:
        correct = False

    feedback = exercise.get("feedback_correct" if correct else "feedback_incorrect", "")
    score = int(exercise.get("points", 1)) if correct else 0
    return correct, feedback or "", score, submitted


def public_exercise(exercise):
    """Return a browser-safe copy without answer keys for objective tasks."""
    result = dict(exercise)
    if exercise["type"] in OBJECTIVE_TYPES:
        # Shape metadata helps the browser render the right control without
        # revealing the answer itself.
        result["answer_shape"] = (
            "list"
            if isinstance(exercise.get("answer"), (list, tuple, dict))
            else "value"
        )
        for field in ANSWER_FIELDS:
            result.pop(field, None)
    return result
