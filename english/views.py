"""Views for the NOVA English Academy.

Every reward-bearing action is delegated to :mod:`english.services`, which writes
progress server-side and reuses NOVA's XP ledger and achievement engine.
"""
from __future__ import annotations

import json

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404, JsonResponse
from django.shortcuts import redirect, render
from django.utils import translation
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy as _lazy
from django.views.decorators.http import require_POST

from achievements.services import evaluate_achievements

from . import content, services
from .content_i18n import content_value, language, localize, russian, word_example_translation, word_translation
from .models import ExerciseAttempt, VocabularyProgress
from .validation import _as_bool, public_exercise

SKILL_LABELS = {
    "grammar": _lazy("Grammar"),
    "vocabulary": _lazy("Vocabulary"),
    "reading": _lazy("Reading"),
    "listening": _lazy("Listening"),
    "writing": _lazy("Writing"),
    "speaking": _lazy("Speaking"),
    "pronunciation": _lazy("Pronunciation"),
    "practical": _lazy("Practical English"),
}

PAGE_KEYS = {
    "dashboard": "dashboard",
    "curriculum": "curriculum",
    "grammar": "grammar",
    "daily": "daily",
    "vocabulary": "vocabulary",
    "placement": "placement",
    "mistakes": "mistakes",
    "analytics": "analytics",
    "ielts": "ielts",
    "cefr": "cefr",
    "exam_task": "ielts",
    "writing_lab": "ielts",
    "speaking_lab": "ielts",
    "mock": "mock",
}


def _language():
    return translation.get_language() or "en"


def _localized(item, *fields):
    """Return a copy with ``<field>_display`` values for the active UI language.

    The taught language stays English. Uzbek learners also receive the full
    Uzbek explanations in lesson content; this helper only localises interface
    labels and catalog titles.
    """
    if not item:
        return item
    result = dict(item)
    for field in fields:
        result[f"{field}_display"] = content_value(item, field)
    result["skill_display"] = str(SKILL_LABELS.get(item.get("skill", ""), item.get("skill", "")))
    return result


_FEEDBACK_UZ = {
    "Correct. Well done.": "To'g'ri. Yaxshi ishladingiz.",
    "Not quite. Review the lesson and try again.": "To'g'ri emas. Darsni qayta ko'rib, yana sinang.",
}


def _localized_attempt_texts(exercise_id, correct, feedback, explanation=""):
    """Localize generated feedback for the active UI language."""
    active = language()
    if active.startswith("uz"):
        return _FEEDBACK_UZ.get(feedback, feedback), explanation
    if not active.startswith("ru"):
        return feedback, explanation
    exercise = content.get_exercise(exercise_id) or {}
    key = "feedback_correct_ru" if correct else "feedback_incorrect_ru"
    feedback = exercise.get(key) or russian(feedback) or feedback
    explanation = exercise.get("explanation_ru") or russian(explanation) or explanation
    return feedback, explanation


def _require(item, message):
    if not item:
        raise Http404(message)
    return item


def _public_reading(passage):
    if not passage:
        return None
    result = dict(passage)
    result["questions"] = [
        {key: value for key, value in question.items() if key != "answer"}
        for question in passage.get("questions", [])
    ]
    return _localized(result, "title")


def _public_listening(script):
    if not script:
        return None
    result = dict(script)
    result["questions"] = [
        {key: value for key, value in question.items() if key != "answer"}
        for question in script.get("questions", [])
    ]
    return _localized(result, "title")


def exercise_payload(exercise):
    """Build the shared, answer-key-free payload used by every exercise view."""
    if not exercise:
        return None
    return {
        "data": public_exercise(exercise),
        "reading": _public_reading(content.get_reading(exercise.get("passage_id")))
        if exercise.get("passage_id")
        else None,
        "listening": _public_listening(content.get_listening(exercise.get("script_id")))
        if exercise.get("script_id")
        else None,
    }


def _exercise_view(exercise_id):
    return exercise_payload(content.get_exercise(exercise_id))


def _json_body(request):
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return None
    return payload if isinstance(payload, dict) else None


def _json_error(message, status=400):
    return JsonResponse({"ok": False, "error": str(message)}, status=status)


@login_required
def dashboard(request):
    evaluate_achievements(request.user)
    context = services.dashboard_context(request.user)
    context["page_key"] = PAGE_KEYS["dashboard"]
    context["levels"] = [_localized(level, "name", "description") for level in context["levels"]]
    context["courses"] = [_localized(course, "title", "description") for course in context["courses"]]
    context["current_level_info"] = _localized(
        content.get_level(context["current_level"]), "name", "description"
    )
    if context["continue_lesson"]:
        context["continue_lesson"] = _localized(context["continue_lesson"], "title")
    for item in context["courses"]:
        if item.get("next_lesson"):
            item["next_lesson"] = _localized(item["next_lesson"], "title")
    return render(request, "english/dashboard.html", context)


@login_required
def curriculum(request):
    done = services.completed_lesson_ids(request.user)
    levels = []
    for level in content.levels():
        lessons = content.lessons_for_level(level["code"])
        done_count = sum(1 for lesson in lessons if lesson["id"] in done)
        level_rows = services.course_progress_rows(request.user, level["code"])
        courses = [_localized(course, "title", "description") for course in level_rows]
        levels.append(
            {
                **_localized(level, "name", "description"),
                "courses": courses,
                "lessons_done": done_count,
                "lessons_total": len(lessons),
                "percent": round(100 * done_count / len(lessons)) if lessons else 0,
            }
        )
    return render(
        request,
        "english/curriculum.html",
        {
            "page_key": PAGE_KEYS["curriculum"],
            "levels": levels,
            "counts": content.public_payload()["counts"],
            "skill_counts": content.public_payload()["skill_counts"],
        },
    )


@login_required
def level_detail(request, level_code):
    level = _require(content.get_level(level_code), _("Unknown English level."))
    done = services.completed_lesson_ids(request.user)
    lessons = content.lessons_for_level(level_code)
    done_count = sum(1 for lesson in lessons if lesson["id"] in done)
    courses = [
        _localized(course, "title", "description")
        for course in services.course_progress_rows(request.user, level_code)
    ]
    return render(
        request,
        "english/level.html",
        {
            "page_key": PAGE_KEYS["curriculum"],
            "level": _localized(level, "name", "description"),
            "courses": courses,
            "lessons_done": done_count,
            "lessons_total": len(lessons),
            "percent": round(100 * done_count / len(lessons)) if lessons else 0,
        },
    )


@login_required
def course_detail(request, course_id):
    course = _require(content.get_course(course_id), _("Unknown English course."))
    done = services.completed_lesson_ids(request.user)
    units = []
    for unit in content.units_for_course(course_id):
        lessons = []
        for lesson in content.lessons_for_course(course_id):
            if lesson["unit_id"] != unit["id"]:
                continue
            item = _localized(lesson, "title")
            item["completed"] = lesson["id"] in done
            lessons.append(item)
        units.append({**_localized(unit, "title"), "lessons": lessons})
    progress = content.course_progress(course_id, done)
    return render(
        request,
        "english/course.html",
        {
            "page_key": PAGE_KEYS["curriculum"],
            "course": _localized(course, "title", "description"),
            "level": _localized(content.get_level(course["level"]), "name"),
            "units": units,
            "progress": progress,
        },
    )


@login_required
def unit_detail(request, unit_id):
    unit = _require(content.get_unit(unit_id), _("Unknown English unit."))
    course = _require(content.get_course(unit["course_id"]), _("Unknown English course."))
    done = services.completed_lesson_ids(request.user)
    lessons = []
    for lesson in content.lessons_for_course(course["id"]):
        if lesson["unit_id"] != unit["id"]:
            continue
        item = _localized(lesson, "title")
        item["completed"] = lesson["id"] in done
        lessons.append(item)
    return render(
        request,
        "english/unit.html",
        {
            "page_key": PAGE_KEYS["curriculum"],
            "unit": _localized(unit, "title"),
            "course": _localized(course, "title"),
            "lessons": lessons,
        },
    )


@login_required
def lesson_detail(request, lesson_id):
    from . import lesson_enrichment

    lesson = _require(content.get_lesson(lesson_id), _("Unknown English lesson."))
    enriched = lesson_enrichment.enrich_lesson(lesson)
    readiness = services.lesson_completion_readiness(request.user, lesson_id)
    done = services.completed_lesson_ids(request.user)
    exercises = []
    for exercise in content.exercises_for_lesson(lesson_id):
        view = _exercise_view(exercise["id"])
        if view:
            view["data"] = _localized(view["data"], "prompt")
            exercises.append(view)
    exercise_ids = [item["data"]["id"] for item in exercises]
    previous_attempts = {
        attempt.exercise_id: attempt
        for attempt in ExerciseAttempt.objects.filter(
            user=request.user, exercise_id__in=exercise_ids
        ).order_by("created_at")
    }
    for item in exercises:
        attempt = previous_attempts.get(item["data"]["id"])
        if attempt is not None:
            attempt.feedback_display, _explanation_display = _localized_attempt_texts(
                item["data"]["id"], attempt.is_correct, attempt.feedback
            )
        item["attempt"] = attempt
    return render(
        request,
        "english/lesson.html",
        {
            "page_key": PAGE_KEYS["curriculum"],
            "lesson": _localized(enriched, "title"),
            "course": _localized(content.get_course(lesson["course_id"]), "title"),
            "unit": _localized(content.get_unit(lesson["unit_id"]), "title"),
            "exercises": exercises,
            "completed": lesson_id in done,
            "readiness": readiness,
        },
    )


@login_required
@require_POST
def complete_lesson(request, lesson_id):
    if request.POST.get("lesson_id") != lesson_id:
        return _json_error(_("Invalid lesson submission."))
    result = services.complete_lesson(request.user, lesson_id)
    if not result.get("ok"):
        messages.error(request, result.get("error", _("Could not complete this lesson.")))
        return redirect("english:curriculum")
    if result.get("created"):
        messages.success(
            request,
            _("Lesson complete! %(xp)s XP added.") % {"xp": result.get("xp_awarded", 0)},
        )
    else:
        messages.info(request, _("This lesson was already completed."))
    return redirect("english:lesson_detail", lesson_id=lesson_id)


@login_required
@require_POST
def exercise_check(request):
    payload = _json_body(request)
    if payload is None:
        return _json_error(_("Invalid JSON payload."))
    exercise_id = str(payload.get("exercise_id", "")).strip()
    result = services.record_exercise_attempt(
        request.user,
        exercise_id,
        payload.get("answer", payload.get("submitted", {})),
        client_id=str(payload.get("client_id", "")),
        task_key=str(payload.get("task_key", "")),
    )
    if not result.get("ok"):
        return _json_error(result.get("error", _("Could not check this answer.")))
    result["feedback"], result["explanation_uz"] = _localized_attempt_texts(
        exercise_id,
        bool(result.get("correct")),
        result.get("feedback", ""),
        result.get("explanation_uz", ""),
    )
    return JsonResponse(result)


@login_required
def daily(request):
    plan = services.daily_tasks(request.user)
    for task in plan["tasks"]:
        task["display_title"] = task["title_uz"] if _language().startswith("uz") else task["title"]
        if task.get("exercise"):
            inner = task["exercise"].get("data")
            if inner:
                task["exercise"]["data"] = _localized(inner, "prompt")
        if task["type"] in {"writing", "speaking"} and task.get("prompt"):
            prompt = task["prompt"]
            task["exercise_view"] = {
                "data": {
                    "id": prompt["id"],
                    "type": "writing_self" if task["type"] == "writing" else "speaking_self",
                    "prompt": prompt["prompt"],
                    "prompt_uz": prompt["prompt_uz"],
                    "points": task["points"],
                    "model_answer": prompt["model_answer"],
                    "checklist": prompt["checklist"],
                    "guidance_uz": prompt["guidance_uz"],
                },
                "attempt": None,
            }
    return render(
        request,
        "english/daily.html",
        {
            "page_key": PAGE_KEYS["daily"],
            "plan": plan,
            "summary": services.daily_summary(request.user),
            "weekly": services.weekly_progress(request.user),
            "streak": request.user.profile.streak,
        },
    )


@login_required
@require_POST
def vocabulary_status(request):
    payload = _json_body(request)
    if payload is None:
        return _json_error(_("Invalid JSON payload."))
    result = services.set_word_status(
        request.user, str(payload.get("word_id", "")), str(payload.get("status", ""))
    )
    return JsonResponse(result, status=200 if result.get("ok") else 400)


@login_required
@require_POST
def vocabulary_review(request):
    payload = _json_body(request)
    if payload is None:
        return _json_error(_("Invalid JSON payload."))
    answer = payload.get("answer", payload.get("selected"))
    result = services.review_word(
        request.user,
        str(payload.get("word_id", "")),
        correct=_as_bool(payload.get("correct")) if answer is None else None,
        task_key=str(payload.get("task_key", "")),
        answer=str(answer) if answer is not None else None,
    )
    return JsonResponse(result, status=200 if result.get("ok") else 400)


@login_required
def vocabulary_quiz(request):
    word_id = request.GET.get("word_id", "").strip()
    quiz = services.vocabulary_quiz(request.user, word_id)
    if not quiz:
        return _json_error(_("Unknown vocabulary word."), 404)
    return JsonResponse({"ok": True, "quiz": quiz})


@login_required
@require_POST
def reflection_submit(request):
    payload = _json_body(request)
    if payload is None:
        return _json_error(_("Invalid JSON payload."))
    result = services.submit_reflection(
        request.user,
        str(payload.get("kind", "")),
        str(payload.get("prompt_id", "")),
        payload.get("self_score", 3),
        payload.get("checklist", []),
        payload.get("reflection", ""),
        task_key=str(payload.get("task_key", "")),
    )
    return JsonResponse(result, status=200 if result.get("ok") else 400)


@login_required
def vocabulary(request):
    categories = [_localized(category, "title", "description") for category in content.vocab_categories()]
    category_id = request.GET.get("category", "").strip()
    selected = next((item for item in categories if item["id"] == category_id), None)
    words = content.words_for_category(category_id) if selected else list(content.VOCAB_WORDS)
    progress = {
        row.word_id: row
        for row in VocabularyProgress.objects.filter(user=request.user)
    }
    word_rows = []
    for word in words:
        row = dict(word)
        state = progress.get(word["id"])
        row["state"] = state
        row["status_display"] = (
            str(state.get_status_display()) if state else str(_("Not started"))
        )
        word_rows.append(row)
    return render(
        request,
        "english/vocabulary.html",
        {
            "page_key": PAGE_KEYS["vocabulary"],
            "categories": categories,
            "selected_category": selected,
            "words": word_rows,
            "summary": services.vocabulary_summary(request.user),
            "status_choices": [
                {"value": value, "label": str(label)}
                for value, label in VocabularyProgress.Status.choices
            ],
        },
    )


@login_required
def ielts(request):
    return render(
        request,
        "english/exam_hub.html",
        {
            "page_key": PAGE_KEYS["ielts"],
            "area": "ielts",
            "title": _("IELTS Preparation"),
            "intro": _(
                "Original practice tasks for all four IELTS skill areas. Objective answers are checked on the server; writing and speaking use model answers and structured self-assessment."
            ),
            "sections": [_localized(section, "title", "description") for section in content.IELTS_SECTIONS],
        },
    )


@login_required
def cefr(request):
    return render(
        request,
        "english/exam_hub.html",
        {
            "page_key": PAGE_KEYS["cefr"],
            "area": "cefr",
            "title": _("CEFR Preparation"),
            "intro": _(
                "Level-based reading, listening, writing and speaking practice from A1 to C1, with original mock tests for every level."
            ),
            "sections": [_localized(section, "title", "description") for section in content.CEFR_SECTIONS],
        },
    )


def _section(kind, section_id):
    collection = content.IELTS_SECTIONS if kind == "ielts" else content.CEFR_SECTIONS
    return next((item for item in collection if item["id"] == section_id), None)


@login_required
def exam_section(request, kind, section_id):
    if kind not in {"ielts", "cefr"}:
        raise Http404(_("Unknown preparation area."))
    section = _require(_section(kind, section_id), _("Unknown preparation section."))
    items = []
    if kind == "ielts":
        for task in section["tasks"]:
            item = {"kind": "task", "prompt": task["prompt"], "prompt_uz": task["prompt_uz"]}
            if task.get("exercise_id"):
                item["kind"] = "exercise"
                item["view"] = _exercise_view(task["exercise_id"])
            else:
                item["model_answer"] = task.get("model_answer", "")
                item["checklist"] = task.get("checklist", [])
            items.append(item)
    else:
        for raw in section["items"]:
            kind_key = raw["kind"]
            item = {"kind": kind_key}
            if kind_key == "task":
                item.update(raw)
            elif kind_key == "exercise":
                item["view"] = _exercise_view(raw["id"])
            elif kind_key == "passage":
                item["data"] = _public_reading(content.get_reading(raw["id"]))
            elif kind_key == "script":
                item["data"] = _public_listening(content.get_listening(raw["id"]))
            elif kind_key == "lesson":
                item["data"] = _localized(content.get_lesson(raw["id"]), "title")
            elif kind_key == "writing_prompt":
                item["data"] = content.get_writing_prompt(raw["id"])
            elif kind_key == "speaking_prompt":
                item["data"] = content.get_speaking_prompt(raw["id"])
            elif kind_key == "mock_test":
                mock = next((item for item in content.MOCK_TESTS if item["id"] == raw["id"]), None)
                item["data"] = _localized(mock, "title")
            items.append(item)
    return render(
        request,
        "english/exam_section.html",
        {
            "page_key": PAGE_KEYS[kind],
            "area": kind,
            "section": _localized(section, "title", "description"),
            "items": items,
        },
    )


@login_required
def mock_tests(request):
    tests = [_localized(test, "title", "description") for test in content.MOCK_TESTS]
    attempts = {
        row.exercise_id: row
        for row in ExerciseAttempt.objects.filter(user=request.user, is_correct=True)
    }
    for test in tests:
        test["correct_count"] = sum(1 for ex_id in test["exercise_ids"] if ex_id in attempts)
    return render(
        request,
        "english/mock_tests.html",
        {"page_key": PAGE_KEYS["mock"], "tests": tests},
    )


@login_required
def mock_test_detail(request, mock_id):
    test = next((item for item in content.MOCK_TESTS if item["id"] == mock_id), None)
    _require(test, _("Unknown mock test."))
    exercises = []
    for exercise_id in test["exercise_ids"]:
        view = _exercise_view(exercise_id)
        if view:
            view["data"] = _localized(view["data"], "prompt")
            exercises.append(view)
    return render(
        request,
        "english/mock_test.html",
        {
            "page_key": PAGE_KEYS["mock"],
            "test": _localized(test, "title", "description"),
            "level": _localized(content.get_level(test["level"]), "name"),
            "exercises": exercises,
            "history": services.MockAttempt.objects.filter(
                user=request.user, mock_id=mock_id
            )[:5],
        },
    )


# ---------------------------------------------------------------------------
# English Academy 2.0 pages and endpoints
# ---------------------------------------------------------------------------

@login_required
def grammar_master(request):
    context = services.grammar_mastery_context(request.user)
    context["page_key"] = PAGE_KEYS["grammar"]
    return render(request, "english/grammar_master.html", context)


@login_required
def grammar_topic(request, topic_id):
    topic = _require(content.get_grammar_topic(topic_id), _("Unknown grammar topic."))
    topic = dict(topic)
    topic["homework"] = [
        dict(row, task=content_value(row, "task") or row.get("task", ""))
        for row in topic.get("homework", [])
    ]
    context = services.grammar_mastery_context(request.user)
    row = next((item for item in context["topics"] if item["topic"]["id"] == topic_id), None)
    practice = {}
    for level, exercises in topic["practice"].items():
        practice[level] = [exercise_payload(exercise) for exercise in exercises]
    return render(
        request,
        "english/grammar_topic.html",
        {
            "page_key": PAGE_KEYS["grammar"],
            "topic": row["topic"] if row else topic,
            "mastery": row["state"] if row else None,
            "prerequisites": row["prerequisites"] if row else [],
            "practice": practice,
            "summary": context,
        },
    )


@login_required
def placement_intro(request):
    sessions = services.PlacementSession.objects.filter(user=request.user).order_by("-started_at")[:5]
    return render(
        request,
        "english/placement.html",
        {
            "page_key": PAGE_KEYS["placement"],
            "config": content.PLACEMENT_CONFIG,
            "sessions": sessions,
        },
    )


@login_required
@require_POST
def placement_start(request):
    payload = _json_body(request)
    if payload is None:
        return _json_error(_("Invalid JSON payload."))
    result = services.placement_start(request.user, str(payload.get("client_id", "")))
    return JsonResponse(result)


@login_required
@require_POST
def placement_answer(request):
    payload = _json_body(request)
    if payload is None:
        return _json_error(_("Invalid JSON payload."))
    try:
        session_id = int(payload.get("session_id", 0))
    except (TypeError, ValueError):
        return _json_error(_("Invalid placement session."))
    result = services.placement_answer(
        request.user,
        session_id,
        str(payload.get("question_id", "")),
        payload.get("answer", payload.get("submitted", {})),
    )
    return JsonResponse(result, status=200 if result.get("ok") else 400)


@login_required
def placement_result(request, session_id):
    session = services.PlacementSession.objects.filter(
        user=request.user, pk=session_id
    ).first()
    if not session:
        raise Http404(_("Unknown placement result."))
    if session.status != services.PlacementSession.Status.COMPLETED:
        return redirect("english:placement")
    return render(
        request,
        "english/placement_result.html",
        {"page_key": PAGE_KEYS["placement"], **services.placement_result_context(session)},
    )


@login_required
def mistakes(request):
    return render(
        request,
        "english/mistakes.html",
        {"page_key": PAGE_KEYS["mistakes"], **services.mistake_context(request.user)},
    )


@login_required
def analytics(request):
    return render(
        request,
        "english/analytics.html",
        {"page_key": PAGE_KEYS["analytics"], **services.analytics_context(request.user)},
    )


@login_required
def exam_task(request, task_id):
    task = _require(content.get_exam_task(task_id), _("Unknown exam task."))
    return render(
        request,
        "english/exam_task.html",
        {
            "page_key": PAGE_KEYS["exam_task"],
            "task": services.public_exam_task(task),
            "history": services.lab_history(request.user, services.SkillLabSubmission.Kind.EXAM),
            "audio_label_uz": content.exam_library.AUDIO_LABEL_UZ
            if hasattr(content, "exam_library")
            else "Sintezlangan nutq (transkriptdan)",
        },
    )


@login_required
@require_POST
def exam_task_complete(request, task_id):
    task = _require(content.get_exam_task(task_id), _("Unknown exam task."))
    payload = _json_body(request)
    if payload is None:
        return _json_error(_("Invalid JSON payload."))
    result = services.submit_lab(
        request.user,
        services.SkillLabSubmission.Kind.EXAM,
        task_id,
        self_score=payload.get("self_score"),
        checklist=payload.get("checklist", []),
        reflection=payload.get("reflection", ""),
        elapsed_seconds=payload.get("elapsed_seconds", 0),
        client_id=str(payload.get("client_id", "")),
    )
    return JsonResponse(result, status=200 if result.get("ok") else 400)


@login_required
def writing_lab(request):
    entries = [
        {
            **entry,
            "level_display": entry["level"],
        }
        for entry in content.WRITING_LAB_ENTRIES
    ]
    return render(
        request,
        "english/lab_hub.html",
        {
            "page_key": PAGE_KEYS["writing_lab"],
            "lab_kind": "writing",
            "title": _("Writing Lab"),
            "lede": _(
                "Plan, draft and review original writing tasks with model answers and transparent rubrics. NOVA does not pretend to grade essays with AI."
            ),
            "entries": entries,
            "history": services.lab_history(request.user, services.SkillLabSubmission.Kind.WRITING),
        },
    )


@login_required
def writing_lab_detail(request, entry_id):
    entry = _require(content.get_lab_entry("writing", entry_id), _("Unknown writing task."))
    return render(
        request,
        "english/lab_detail.html",
        {
            "page_key": PAGE_KEYS["writing_lab"],
            "lab_kind": "writing",
            "entry": entry,
            "history": services.lab_history(request.user, services.SkillLabSubmission.Kind.WRITING),
        },
    )


@login_required
def speaking_listening_lab(request):
    return render(
        request,
        "english/lab_hub.html",
        {
            "page_key": PAGE_KEYS["speaking_lab"],
            "lab_kind": "speaking",
            "title": _("Speaking & Listening Lab"),
            "lede": _(
                "Practice with original prompts and model responses. Listening uses clearly labelled browser-generated speech from transcripts; recording stays local to your browser."
            ),
            "speaking_entries": content.SPEAKING_LAB_ENTRIES,
            "listening_entries": content.LISTENING_LAB_ENTRIES,
            "audio_label_uz": "Sintezlangan nutq (transkriptdan)",
        },
    )


@login_required
def lab_detail(request, kind, entry_id):
    if kind not in {"speaking", "listening"}:
        raise Http404(_("Unknown lab type."))
    entry = _require(content.get_lab_entry(kind, entry_id), _("Unknown lab task."))
    views = []
    if kind == "listening":
        for exercise_id in entry.get("questions", []):
            view = _exercise_view(exercise_id)
            if view:
                views.append(view)
        script = content.get_listening(entry["script_id"])
        transcript = script["tts_text"] if script else ""
    else:
        transcript = ""
    return render(
        request,
        "english/lab_detail.html",
        {
            "page_key": PAGE_KEYS["speaking_lab"],
            "lab_kind": kind,
            "entry": entry,
            "views": views,
            "transcript": transcript,
            "audio_label_uz": "Sintezlangan nutq (transkriptdan)",
            "history": services.lab_history(request.user, kind),
        },
    )


@login_required
@require_POST
def lab_submit(request, kind, entry_id):
    payload = _json_body(request)
    if payload is None:
        return _json_error(_("Invalid JSON payload."))
    result = services.submit_lab(
        request.user,
        kind,
        entry_id,
        self_score=payload.get("self_score"),
        checklist=payload.get("checklist", []),
        reflection=payload.get("reflection", ""),
        elapsed_seconds=payload.get("elapsed_seconds", 0),
        client_id=str(payload.get("client_id", "")),
    )
    return JsonResponse(result, status=200 if result.get("ok") else 400)


@login_required
@require_POST
def mock_attempt_submit(request, mock_id):
    payload = _json_body(request)
    if payload is None:
        return _json_error(_("Invalid JSON payload."))
    result = services.record_mock_attempt(
        request.user,
        mock_id,
        payload.get("answers", {}),
        elapsed_seconds=payload.get("elapsed_seconds", 0),
        client_id=str(payload.get("client_id", "")),
    )
    return JsonResponse(
        {key: value for key, value in result.items() if key != "attempt"},
        status=200 if result.get("ok") else 400,
    )
