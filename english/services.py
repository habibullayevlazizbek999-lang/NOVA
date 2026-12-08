"""Business logic for NOVA English Academy progress and rewards.

All reward-bearing writes are server-side and idempotent. XP goes through the
existing ``space.services.grant_xp`` ledger; badges and streaks go through the
existing achievement services. No client-supplied score is trusted.
"""
from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

from django.db import transaction
from django.utils import timezone
from django.utils.formats import date_format
from django.utils.translation import gettext as _

from achievements.services import evaluate_achievements, register_streak_activity
from accounts.models import ActivityType, Profile, log_activity
from space.services import grant_xp

from . import content
from .content_i18n import catalog_text, language, word_translation
from .models import (
    DailyTaskCompletion,
    ExerciseAttempt,
    GrammarMastery,
    LessonCompletion,
    MistakeEntry,
    MistakeEvent,
    MockAttempt,
    PlacementSession,
    ReflectionSubmission,
    SkillLabSubmission,
    VocabularyProgress,
)
from .validation import OBJECTIVE_TYPES, public_exercise, validate_answer
from . import exam_library, grammar_library

DAILY_GOAL = 5
DAILY_TASK_XP = 5
VOCAB_REVIEW_XP = 4
WRITING_XP = 8
MOCK_XP = 12
PLACEMENT_QUESTIONS_PER_SESSION = 12


def _localdate():
    return timezone.localdate()


def _profile(user):
    profile, _created = Profile.objects.get_or_create(user=user)
    return profile


def _text(value):
    """Normalise short text for server-side vocabulary answer checks."""
    return " ".join(str(value or "").strip().lower().replace("’", "'").split())


def _task_binding(user, task_key, expected_type, target_id, day=None):
    """Return an error string when a client tries to bind the wrong task."""
    if not task_key:
        return None
    plan = daily_tasks(user, day or _localdate())
    task = _find_daily_task(plan, task_key)
    if not task:
        return _("This task is not part of today's plan.")
    if task["type"] != expected_type or str(task["target_id"]) != str(target_id):
        return _("This reward does not match the submitted task.")
    return None


def _public_exercise_view(exercise):
    """Server-safe exercise payload including sanitised source material."""
    from . import views  # local import avoids a module-level circular dependency

    result = views.exercise_payload(exercise)
    return result


def _topic_id_for_exercise(exercise):
    for topic in grammar_library.TOPICS:
        for exercises in topic["practice"].values():
            if any(item["id"] == exercise["id"] for item in exercises):
                return topic["id"]
    return ""


def _record_mistake(user, exercise, correct, feedback):
    """Keep a user-owned correction record for every wrong objective answer."""
    if correct:
        return
    entry, _created = MistakeEntry.objects.get_or_create(
        user=user,
        exercise_id=exercise["id"],
        defaults={
            "lesson_id": exercise.get("lesson_id", ""),
            "topic_id": _topic_id_for_exercise(exercise),
            "skill": exercise.get("skill", ""),
            "question": exercise.get("prompt", ""),
            "correct_answer": {
                "answer": exercise.get("answer"),
                "acceptable": exercise.get("acceptable", []),
            },
            "explanation_uz": exercise.get("explanation_uz", "")
            or exercise.get("feedback_incorrect", "")
            or feedback
            or "",
        },
    )
    entry.last_seen_at = timezone.now()
    entry.save(update_fields=["last_seen_at"])
    MistakeEvent.objects.create(mistake=entry, is_correct=False)


def _resolve_mistake(user, exercise_id, correct):
    if not correct:
        return
    entry = MistakeEntry.objects.filter(user=user, exercise_id=exercise_id).first()
    if not entry:
        return
    entry.retry_count += 1
    if correct:
        entry.correct_retry_count += 1
        entry.resolved = True
    entry.last_seen_at = timezone.now()
    entry.save(update_fields=["retry_count", "correct_retry_count", "resolved", "last_seen_at"])
    MistakeEvent.objects.create(mistake=entry, is_correct=True)


def _performance_hints(user):
    weak_exercises = list(
        MistakeEntry.objects.filter(user=user, resolved=False)
        .order_by("-last_seen_at", "exercise_id")
        .values_list("exercise_id", flat=True)[:5]
    )
    difficult_words = list(
        VocabularyProgress.objects.filter(
            user=user, status=VocabularyProgress.Status.DIFFICULT
        )
        .order_by("due_date", "word_id")
        .values_list("word_id", flat=True)[:10]
    )
    return weak_exercises, difficult_words


def completed_lesson_ids(user):
    if not user or not user.is_authenticated:
        return set()
    return set(
        LessonCompletion.objects.filter(user=user).values_list("lesson_id", flat=True)
    )


def current_level(user):
    return content.level_for_progress(completed_lesson_ids(user))


def next_lesson(user):
    return content.next_lesson(completed_lesson_ids(user))


def course_progress_rows(user, level=None):
    done = completed_lesson_ids(user)
    courses = content.courses_for_level(level) if level else content.COURSES
    rows = []
    for course in courses:
        progress = content.course_progress(course["id"], done)
        remaining = [
            lesson
            for lesson in content.lessons_for_course(course["id"])
            if lesson["id"] not in done
        ]
        rows.append(
            {
                **course,
                **progress,
                "completed": progress["done"] == progress["total"] and progress["total"] > 0,
                "next_lesson": remaining[0] if remaining else None,
                "level_name": content.get_level(course["level"])["name"],
            }
        )
    return rows


def _xp_for_attempt(exercise, score):
    return max(2, int(score // 5)) if score else 0


def record_exercise_attempt(user, exercise_id, submitted, client_id="", task_key="", day=None):
    exercise = content.get_exercise(exercise_id)
    if not exercise or exercise["type"] not in OBJECTIVE_TYPES:
        return {"ok": False, "error": _("Unknown objective exercise.")}

    client_id = str(client_id or "").strip()[:120]
    if client_id:
        existing = ExerciseAttempt.objects.filter(
            user=user, exercise_id=exercise_id, client_id=client_id
        ).first()
        if existing:
            return {
                "ok": True,
                "already_saved": True,
                "correct": existing.is_correct,
                "feedback": existing.feedback,
                "score": existing.score,
                "max_score": int(exercise.get("points", 1)),
                "xp_awarded": existing.awarded_xp,
                "explanation_uz": exercise.get("explanation_uz", ""),
            }

    active_day = day or _localdate()
    active_plan = daily_tasks(user, active_day) if task_key else None
    if task_key:
        daily_task = _find_daily_task(active_plan, task_key)
        if not daily_task or str(daily_task["target_id"]) != str(exercise_id):
            return {"ok": False, "error": _("This reward does not match the submitted exercise.")}

    correct, feedback, score, normalized = validate_answer(exercise, submitted)
    max_score = int(exercise.get("points", 1))
    first_correct = correct and not ExerciseAttempt.objects.filter(
        user=user, exercise_id=exercise_id, is_correct=True
    ).exists()

    with transaction.atomic():
        attempt = ExerciseAttempt.objects.create(
            user=user,
            exercise_id=exercise_id,
            lesson_id=exercise.get("lesson_id", ""),
            client_id=client_id,
            submitted=normalized if isinstance(normalized, (dict, list)) else {"answer": normalized},
            is_correct=correct,
            score=score,
            feedback=feedback,
        )
        awarded = 0
        if task_key:
            daily = complete_daily_task(
                user,
                task_key,
                active_day,
                correct,
                score,
                max_score,
                verification=DailyTaskCompletion.Verification.SERVER,
                plan=active_plan,
            )
            if not daily.get("ok"):
                raise ValueError(daily.get("error", _("Invalid daily task.")))
            awarded = int(daily.get("xp_awarded", 0))
        elif correct:
            amount = _xp_for_attempt(exercise, score)
            if grant_xp(user, amount, f"english:exercise:{exercise_id}"):
                awarded = amount
        if awarded:
            attempt.awarded_xp = awarded
            attempt.save(update_fields=["awarded_xp"])

    _record_mistake(user, exercise, correct, feedback)
    _resolve_mistake(user, exercise_id, correct)
    refresh_grammar_mastery(user)
    register_streak_activity(user)
    if first_correct:
        log_activity(
            user,
            ActivityType.PROFILE,
            _("Completed an English exercise"),
            exercise.get("prompt", "")[:240],
            metadata={"module": "english", "exercise_id": exercise_id},
        )
    evaluate_achievements(user)
    return {
        "ok": True,
        "already_saved": False,
        "correct": correct,
        "feedback": feedback,
        "score": score,
        "max_score": max_score,
        "xp_awarded": awarded,
        "explanation_uz": exercise.get("explanation_uz", ""),
    }


def lesson_completion_readiness(user, lesson_id):
    """Report whether a learner has answered this lesson's objective exercises."""
    lesson = content.get_lesson(lesson_id)
    if not lesson:
        return {"ready": False, "required": [], "complete": [], "remaining": []}
    objective_ids = [
        exercise_id
        for exercise_id in lesson["exercises"]
        if (content.get_exercise(exercise_id) or {}).get("type") in OBJECTIVE_TYPES
    ]
    complete = set(
        ExerciseAttempt.objects.filter(
            user=user, exercise_id__in=objective_ids, is_correct=True
        ).values_list("exercise_id", flat=True)
    )
    remaining = [exercise_id for exercise_id in objective_ids if exercise_id not in complete]
    return {
        "ready": not remaining,
        "required": objective_ids,
        "complete": [exercise_id for exercise_id in objective_ids if exercise_id in complete],
        "remaining": remaining,
    }


def complete_lesson(user, lesson_id):
    lesson = content.get_lesson(lesson_id)
    if not lesson:
        return {"ok": False, "error": _("Unknown lesson.")}
    readiness = lesson_completion_readiness(user, lesson_id)
    if not readiness["ready"]:
        return {
            "ok": False,
            "error": _("Answer this lesson's objective exercises before completing it."),
            "remaining": readiness["remaining"],
        }
    completion, created = LessonCompletion.objects.get_or_create(
        user=user,
        lesson_id=lesson_id,
        defaults={
            "course_id": lesson["course_id"],
            "level": lesson["level"],
        },
    )
    awarded = 0
    if created:
        amount = int(lesson.get("xp", 10))
        if grant_xp(user, amount, f"english:lesson:{lesson_id}"):
            awarded = amount
        completion.xp_awarded = awarded
        completion.save(update_fields=["xp_awarded"])
        log_activity(
            user,
            ActivityType.PROFILE,
            _("Completed an English lesson"),
            lesson["title"],
            metadata={"module": "english", "lesson_id": lesson_id, "level": lesson["level"]},
        )
    register_streak_activity(user)
    evaluate_achievements(user)
    return {
        "ok": True,
        "created": created,
        "xp_awarded": awarded,
        "level": current_level(user),
        "next_lesson": next_lesson(user),
    }


def set_word_status(user, word_id, status):
    word = content.get_word(word_id)
    if not word:
        return {"ok": False, "error": _("Unknown vocabulary word.")}
    allowed = VocabularyProgress.Status.values
    if status not in allowed:
        return {"ok": False, "error": _("Unknown vocabulary status.")}
    progress, _created = VocabularyProgress.objects.get_or_create(
        user=user, word_id=word_id
    )
    progress.status = status
    progress.save(update_fields=["status"])
    evaluate_achievements(user)
    return {"ok": True, "status": progress.status}


def vocabulary_quiz(user, word_id):
    """Build an answer-key-free vocabulary quiz from server-side content."""
    word = content.get_word(word_id)
    if not word:
        return None
    pool = [
        item
        for item in content.VOCAB_WORDS
        if item["id"] != word_id and item["level"] == word["level"]
    ] or [item for item in content.VOCAB_WORDS if item["id"] != word_id]
    distractors = pool[:3]

    def label(entry):
        # Keep the value as the Uzbek gloss (the server checks against it), but
        # show a Russian gloss in the Russian UI so the quiz is fully localized.
        return word_translation(entry) if language() == "ru" else entry["translation"]

    options = [{"value": word["translation"], "label": label(word)}]
    options.extend(
        {"value": item["translation"], "label": label(item)}
        for item in distractors
        if item["translation"] != word["translation"]
    )
    options = options[:4]
    if language() == "ru":
        prompt = catalog_text(
            "quiz:choose_meaning", "Выберите значение слова “%(word)s”."
        ) % {"word": word["word"]}
    else:
        prompt = _("Choose the Uzbek meaning of “%(word)s”.") % {"word": word["word"]}
    return {
        "word_id": word_id,
        "word": word["word"],
        "prompt": prompt,
        "prompt_uz": _("“%(word)s” so'zining o'zbekcha ma'nosini tanlang.") % {"word": word["word"]},
        "options": options,
        "answer_shape": "value",
    }


def review_word(user, word_id, correct=None, task_key="", day=None, answer=None):
    """Update SRS using a server-checked answer or an explicit self-report."""
    word = content.get_word(word_id)
    if not word:
        return {"ok": False, "error": _("Unknown vocabulary word.")}
    if answer is not None:
        is_correct = _text(answer) == _text(word["translation"])
        verification = DailyTaskCompletion.Verification.SERVER
    elif correct is not None:
        is_correct = bool(correct)
        verification = DailyTaskCompletion.Verification.SELF
    else:
        return {"ok": False, "error": _("Choose an answer before reviewing this word.")}

    today = day or _localdate()
    if task_key:
        existing = DailyTaskCompletion.objects.filter(
            user=user, day=today, task_key=task_key
        ).first()
        if existing:
            progress = VocabularyProgress.objects.filter(
                user=user, word_id=word_id
            ).first()
            return {
                "ok": True,
                "already_saved": True,
                "correct": existing.correct,
                "verification": existing.verification,
                "xp_awarded": 0,
                "due_date": progress.due_date if progress else None,
            }
    active_plan = daily_tasks(user, today) if task_key else None
    if task_key:
        daily_task = _find_daily_task(active_plan, task_key)
        if not daily_task or daily_task["type"] != "vocab" or str(daily_task["target_id"]) != str(word_id):
            return {"ok": False, "error": _("This reward does not match the submitted word.")}

    progress, _created = VocabularyProgress.objects.get_or_create(
        user=user, word_id=word_id
    )
    ease = float(progress.ease_factor)
    interval = int(progress.interval_days)
    progress.review_count += 1
    if verification == DailyTaskCompletion.Verification.SERVER:
        progress.server_review_count += 1
        if is_correct:
            progress.server_correct_count += 1
    if is_correct:
        progress.correct_count += 1
        interval = 1 if interval <= 0 else max(1, round(interval * ease))
        ease = min(3.0, round(ease + 0.1, 2))
        progress.status = (
            VocabularyProgress.Status.LEARNED
            if interval >= 7
            else VocabularyProgress.Status.LEARNING
        )
    else:
        progress.incorrect_count += 1
        interval = 0
        ease = max(1.3, round(ease - 0.2, 2))
        progress.status = VocabularyProgress.Status.DIFFICULT
    progress.ease_factor = Decimal(str(ease))
    progress.interval_days = interval
    progress.due_date = today + timedelta(days=max(1, interval))
    progress.last_reviewed_at = timezone.now()
    progress.save()

    awarded = 0
    if task_key:
        daily = complete_daily_task(
            user,
            task_key,
            today,
            is_correct,
            1 if is_correct else 0,
            1,
            verification=verification,
            plan=active_plan,
        )
        if not daily.get("ok"):
            return daily
        awarded = int(daily.get("xp_awarded", 0))
    elif is_correct and verification == DailyTaskCompletion.Verification.SERVER and grant_xp(
        user, VOCAB_REVIEW_XP, f"english:vocab:{word_id}"
    ):
        awarded = VOCAB_REVIEW_XP
    register_streak_activity(user)
    evaluate_achievements(user)
    return {
        "ok": True,
        "correct": is_correct,
        "verification": verification,
        "xp_awarded": awarded,
        "due_date": progress.due_date,
    }


def _find_daily_task(plan, task_key):
    for task in plan["tasks"]:
        if task["key"] == task_key:
            return task
    return None


def complete_daily_task(
    user,
    task_key,
    day=None,
    correct=True,
    score=0,
    max_score=0,
    verification=DailyTaskCompletion.Verification.SERVER,
    plan=None,
):
    active_day = day or _localdate()
    plan = plan if plan is not None else daily_tasks(user, active_day)
    task = _find_daily_task(plan, task_key)
    if not task:
        return {"ok": False, "error": _("This task is not part of today's plan.")}
    if task["type"] not in {"vocab", "writing", "speaking"} and not (
        task["type"] in {"grammar", "reading", "listening"}
        and str(task["target_id"])
        in {
            exercise["id"]
            for exercise in content.EXERCISES
            if exercise["type"] in OBJECTIVE_TYPES
        }
    ):
        return {"ok": False, "error": _("Invalid daily task target.")}
    completion, created = DailyTaskCompletion.objects.get_or_create(
        user=user,
        day=active_day,
        task_key=task_key,
        defaults={
            "task_type": task["type"],
            "target_id": str(task["target_id"]),
            "correct": bool(correct),
            "score": int(score),
            "max_score": int(max_score),
            "verification": verification,
        },
    )
    awarded = 0
    if created:
        if grant_xp(user, DAILY_TASK_XP, f"english:daily:{active_day}:{task_key}"):
            awarded = DAILY_TASK_XP
        completion.xp_awarded = awarded
        completion.save(update_fields=["xp_awarded"])
        log_activity(
            user,
            ActivityType.PROFILE,
            _("Completed an English daily task"),
            task["title"],
            metadata={"module": "english", "task_key": task_key, "day": str(active_day)},
        )
    elif int(score) > completion.score:
        completion.score = int(score)
        completion.correct = bool(correct)
        completion.save(update_fields=["score", "correct"])
    register_streak_activity(user)
    evaluate_achievements(user)
    return {"ok": True, "created": created, "xp_awarded": awarded}


def daily_tasks(user, day=None):
    active_day = day or _localdate()
    weak_exercises, difficult_words = _performance_hints(user)
    plan = content.daily_plan(
        active_day,
        learned_word_ids=list(
            VocabularyProgress.objects.filter(user=user).values_list("word_id", flat=True)
        ),
        completed_exercise_ids=list(
            ExerciseAttempt.objects.filter(user=user, is_correct=True).values_list(
                "exercise_id", flat=True
            )
        ),
        priority_word_ids=difficult_words,
        priority_exercise_ids=weak_exercises,
    )
    done = {
        item["task_key"]: item
        for item in DailyTaskCompletion.objects.filter(user=user, day=active_day).values()
    }
    tasks = []

    def add(task):
        state = done.get(task["key"])
        task["completed"] = bool(state)
        task["correct"] = bool(state["correct"]) if state else False
        task["score"] = int(state["score"]) if state else 0
        task["xp_awarded"] = int(state["xp_awarded"]) if state else 0
        tasks.append(task)

    for index, word_id in enumerate(plan["vocab"], start=1):
        word = content.get_word(word_id)
        add(
            {
                "key": f"vocab:{word_id}",
                "type": "vocab",
                "title": _("Vocabulary %(index)s: %(word)s")
                % {"index": index, "word": word["word"]},
                "title_uz": _("Lugat %(index)s: %(word)s")
                % {"index": index, "word": word["word"]},
                "target_id": word_id,
                "word": word,
                "quiz": vocabulary_quiz(user, word_id),
                "points": 1,
            }
        )
    for index, exercise_id in enumerate(plan["grammar"], start=1):
        exercise = content.get_exercise(exercise_id)
        add(
            {
                "key": f"grammar:{exercise_id}",
                "type": "grammar",
                "title": _("Grammar exercise %(index)s") % {"index": index},
                "title_uz": _("Grammatika mashqi %(index)s") % {"index": index},
                "target_id": exercise_id,
                "exercise": _public_exercise_view(exercise),
                "points": int(exercise.get("points", 1)),
            }
        )
    for task_type, exercise_id, title, title_uz in (
        ("reading", plan["reading"], _("Reading comprehension"), _("O'qishni tushunish")),
        ("listening", plan["listening"], _("Listening practice"), _("Tinglash amaliyoti")),
    ):
        exercise = content.get_exercise(exercise_id)
        add(
            {
                "key": f"{task_type}:{exercise_id}",
                "type": task_type,
                "title": title,
                "title_uz": title_uz,
                "target_id": exercise_id,
                "exercise": _public_exercise_view(exercise),
                "points": int(exercise.get("points", 1)),
            }
        )
    for index, prompt_id in enumerate(plan["writing"], start=1):
        prompt = content.get_writing_prompt(prompt_id)
        add(
            {
                "key": f"writing:{prompt_id}",
                "type": "writing",
                "title": _("Writing task %(index)s") % {"index": index},
                "title_uz": _("Yozish vazifasi %(index)s") % {"index": index},
                "target_id": prompt_id,
                "prompt": prompt,
                "points": 5,
            }
        )
    speaking = content.get_speaking_prompt(plan["speaking"])
    add(
        {
            "key": f"speaking:{speaking['id']}",
            "type": "speaking",
            "title": _("Speaking prompt"),
            "title_uz": _("Gapirish vazifasi"),
            "target_id": speaking["id"],
            "prompt": speaking,
            "points": 5,
        }
    )
    return {"date": active_day, "plan": plan, "tasks": tasks}


def daily_summary(user, day=None):
    active_day = day or _localdate()
    rows = list(DailyTaskCompletion.objects.filter(user=user, day=active_day))
    total = len(rows)
    correct = sum(1 for row in rows if row.correct)
    server_rows = [
        row for row in rows if row.verification == DailyTaskCompletion.Verification.SERVER
    ]
    scored = sum(1 for row in server_rows if row.max_score > 0)
    accuracy = (
        round(sum(1 for row in server_rows if row.correct) / scored * 100)
        if scored
        else 0
    )
    xp = sum(row.xp_awarded for row in rows)
    return {
        "date": active_day,
        "completed": total,
        "total": 21,
        "correct": correct,
        "accuracy": accuracy,
        "xp": xp,
        "goal": DAILY_GOAL,
        "goal_met": total >= DAILY_GOAL,
        "goal_percent": min(100, round(total / DAILY_GOAL * 100)),
    }


def weekly_progress(user, end_day=None):
    end = end_day or _localdate()
    rows = list(DailyTaskCompletion.objects.filter(user=user, day__gte=end - timedelta(days=6), day__lte=end))
    lessons = list(
        LessonCompletion.objects.filter(
            user=user, completed_at__date__gte=end - timedelta(days=6), completed_at__date__lte=end
        ).values_list("completed_at__date", flat=True)
    )
    result = []
    for offset in range(6, -1, -1):
        day = end - timedelta(days=offset)
        day_rows = [row for row in rows if row.day == day]
        scored = [
            row
            for row in day_rows
            if row.max_score > 0
            and row.verification == DailyTaskCompletion.Verification.SERVER
        ]
        result.append(
            {
                "day": day,
                "label": date_format(day, "D"),
                "completed": len(day_rows),
                "lessons": sum(1 for item in lessons if item == day),
                "accuracy": (
                    round(sum(1 for row in scored if row.correct) / len(scored) * 100)
                    if scored
                    else 0
                ),
                "xp": sum(row.xp_awarded for row in day_rows),
            }
        )
    return result


def quiz_scores(user, limit=5):
    rows = ExerciseAttempt.objects.filter(user=user, is_correct=True).order_by(
        "-created_at"
    )[:60]
    best = {}
    for row in rows:
        current = best.get(row.exercise_id)
        if not current or row.score > current["score"]:
            best[row.exercise_id] = {
                "exercise_id": row.exercise_id,
                "score": row.score,
                "title": content.get_exercise(row.exercise_id).get("prompt", row.exercise_id)
                if content.get_exercise(row.exercise_id)
                else row.exercise_id,
                "created_at": row.created_at,
            }
    return sorted(best.values(), key=lambda item: item["created_at"], reverse=True)[:limit]


def vocabulary_summary(user):
    rows = VocabularyProgress.objects.filter(user=user)
    today = _localdate()
    counts = {status: 0 for status in VocabularyProgress.Status.values}
    for row in rows:
        counts[row.status] += 1
    due = rows.filter(due_date__lte=today).count()
    accuracy = None
    reviewed = sum(row.server_review_count for row in rows)
    if reviewed:
        accuracy = round(sum(row.server_correct_count for row in rows) / reviewed * 100)
    return {
        "total_tracked": rows.count(),
        "catalog_total": len(content.VOCAB_WORDS),
        "counts": counts,
        "due": due,
        "accuracy": accuracy,
        "recent": rows.order_by("-last_reviewed_at", "due_date")[:8],
    }


def dashboard_context(user):
    done = completed_lesson_ids(user)
    profile = _profile(user)
    return {
        "profile": profile,
        "levels": content.levels(),
        "current_level": current_level(user),
        "courses": course_progress_rows(user),
        "completed_lessons": len(done),
        "total_lessons": len(content.LESSONS),
        "continue_lesson": next_lesson(user),
        "vocabulary": vocabulary_summary(user),
        "quiz_scores": quiz_scores(user),
        "weekly": weekly_progress(user),
        "daily": daily_summary(user),
        "achievements": list(
            user.user_achievements.select_related("achievement").order_by("-awarded_at")[:6]
        ),
        "skill_counts": content.public_payload()["skill_counts"],
    }


def submit_reflection(user, kind, prompt_id, self_score, checklist, reflection, task_key="", day=None):
    if kind not in ReflectionSubmission.Kind.values:
        return {"ok": False, "error": _("Unknown reflection type.")}
    prompt = (
        content.get_writing_prompt(prompt_id)
        if kind == ReflectionSubmission.Kind.WRITING
        else content.get_speaking_prompt(prompt_id)
    )
    if not prompt:
        exercise = content.get_exercise(prompt_id)
        expected_type = (
            "writing_self"
            if kind == ReflectionSubmission.Kind.WRITING
            else "speaking_self"
        )
        if exercise and exercise.get("type") == expected_type:
            lesson = content.get_lesson(exercise.get("lesson_id", "")) or {}
            prompt = {**exercise, "level": lesson.get("level", "A1")}
    if not prompt:
        return {"ok": False, "error": _("Unknown prompt.")}
    try:
        score = int(self_score)
    except (TypeError, ValueError):
        return {"ok": False, "error": _("Choose a self-assessment score from 1 to 5.")}
    if not 1 <= score <= 5:
        return {"ok": False, "error": _("Choose a self-assessment score from 1 to 5.")}
    allowed = set(prompt.get("checklist", []))
    selected = [str(item) for item in (checklist or []) if str(item) in allowed]
    text = str(reflection or "").strip()[:2000]
    submission, created = ReflectionSubmission.objects.get_or_create(
        user=user,
        kind=kind,
        prompt_id=prompt_id,
        defaults={
            "level": prompt["level"],
            "self_score": score,
            "checklist": selected,
            "reflection": text,
        },
    )
    if not created:
        return {"ok": True, "already_saved": True, "submission_id": submission.pk, "xp_awarded": 0}

    active_day = day or _localdate()
    if task_key:
        binding_error = _task_binding(user, task_key, kind, prompt_id, active_day)
        if binding_error:
            submission.delete()
            return {"ok": False, "error": binding_error}
    awarded = 0
    if task_key:
        daily = complete_daily_task(user, task_key, active_day, True, score, 5)
        if not daily.get("ok"):
            return {"ok": False, "error": daily.get("error", _("Invalid daily task."))}
        awarded = int(daily.get("xp_awarded", 0))
    elif grant_xp(user, WRITING_XP, f"english:{kind}:{prompt_id}"):
        awarded = WRITING_XP
    register_streak_activity(user)
    evaluate_achievements(user)
    return {"ok": True, "submission_id": submission.pk, "xp_awarded": awarded}


# ---------------------------------------------------------------------------
# 2.0 mastery, placement, notebooks, labs and analytics
# ---------------------------------------------------------------------------

def refresh_grammar_mastery(user):
    """Recompute all grammar mastery rows from real objective attempts."""
    rows = {}
    for topic in grammar_library.TOPICS:
        exercise_ids = set(topic.get("exercise_ids", []))
        for exercises in topic["practice"].values():
            exercise_ids.update(item["id"] for item in exercises)
        attempts = list(
            ExerciseAttempt.objects.filter(user=user, exercise_id__in=exercise_ids)
        )
        total = len(attempts)
        correct = sum(1 for item in attempts if item.is_correct)
        accuracy = round(correct / total * 100) if total else 0
        levels_done = set()
        for item in attempts:
            if not item.is_correct:
                continue
            for level, exercises in topic["practice"].items():
                if any(exercise["id"] == item.exercise_id for exercise in exercises):
                    levels_done.add(level)
        mastery = topic["mastery"]
        score = min(
            100,
            round((accuracy * 0.6) + (len(levels_done) / max(1, len(topic["practice"])) * 40)),
        ) if total else 0
        mastered = (
            correct >= int(mastery["required_correct"])
            and accuracy >= int(mastery["required_accuracy"])
            and len(levels_done) >= int(mastery["min_levels"])
        )
        rows[topic["id"]] = {
            "correct_attempts": correct,
            "total_attempts": total,
            "accuracy": accuracy,
            "mastery_score": score,
            "levels_done": sorted(levels_done),
            "mastered": mastered,
        }
        record, _created = GrammarMastery.objects.update_or_create(
            user=user,
            topic_id=topic["id"],
            defaults={
                "level": topic["level"],
                "correct_attempts": correct,
                "total_attempts": total,
                "mastery_score": score,
                "mastered": mastered,
                "last_practiced_at": max(
                    (item.created_at for item in attempts), default=None
                ),
            },
        )
    return rows


def grammar_mastery_context(user):
    refresh_grammar_mastery(user)
    states = {
        row.topic_id: row for row in GrammarMastery.objects.filter(user=user)
    }
    topics = []
    for topic in grammar_library.TOPICS:
        state = states.get(topic["id"])
        topics.append(
            {
                "topic": grammar_library.public_topic_payload(topic),
                "state": {
                    "mastery_score": state.mastery_score if state else 0,
                    "correct_attempts": state.correct_attempts if state else 0,
                    "total_attempts": state.total_attempts if state else 0,
                    "mastered": state.mastered if state else False,
                    "last_practiced_at": state.last_practiced_at if state else None,
                },
                "prerequisites": [
                    {
                        "id": prerequisite,
                        "title": next(
                            (
                                item["title"]
                                for item in grammar_library.TOPICS
                                if item["id"] == prerequisite
                            ),
                            prerequisite,
                        ),
                        "mastered": bool(
                            states.get(prerequisite) and states[prerequisite].mastered
                        ),
                    }
                    for prerequisite in topic["prerequisites"]
                ],
            }
        )
    mastered = sum(1 for row in states.values() if row.mastered)
    return {
        "topics": topics,
        "mastered": mastered,
        "total": len(grammar_library.TOPICS),
        "percent": round(mastered / len(grammar_library.TOPICS) * 100),
    }


def mistake_context(user, unresolved_only=False):
    entries = MistakeEntry.objects.filter(user=user)
    if unresolved_only:
        entries = entries.filter(resolved=False)
    rows = []
    for entry in entries.prefetch_related("events"):
        exercise = content.get_exercise(entry.exercise_id) or {}
        lesson = content.get_lesson(entry.lesson_id) or {}
        rows.append(
            {
                "entry": entry,
                "question": exercise.get("prompt", entry.question),
                "question_uz": exercise.get("prompt_uz", ""),
                "lesson_title": lesson.get("title", entry.lesson_id),
                "correct_answer": entry.correct_answer.get("answer"),
                "acceptable": entry.correct_answer.get("acceptable", []),
                "events": list(entry.events.all()[:8]),
            }
        )
    return {
        "rows": rows,
        "open_count": MistakeEntry.objects.filter(user=user, resolved=False).count(),
        "resolved_count": MistakeEntry.objects.filter(user=user, resolved=True).count(),
        "improvement": [
            {
                "exercise_id": row["entry"].exercise_id,
                "question": row["question"],
                "retry_count": row["entry"].retry_count,
                "correct_retry_count": row["entry"].correct_retry_count,
                "resolved": row["entry"].resolved,
            }
            for row in rows
            if row["entry"].retry_count
        ],
    }


def _placement_question_for(session):
    used = set(session.used_question_ids or [])
    candidates = [
        question
        for question in exam_library.PLACEMENT_QUESTIONS
        if question["id"] not in used
        and question["difficulty"] <= min(5, session.current_difficulty + 1)
    ]
    if not candidates:
        candidates = [
            question
            for question in exam_library.PLACEMENT_QUESTIONS
            if question["id"] not in used
        ]
    if not candidates:
        return None
    counters = session.skill_scores or {}
    candidates.sort(
        key=lambda question: (
            counters.get(question["skill"], {}).get("total", 0),
            abs(question["difficulty"] - session.current_difficulty),
            question["id"],
        )
    )
    return candidates[0]


def _placement_payload(question):
    exercise = question["exercise"]
    return {
        "question_id": question["id"],
        "skill": question["skill"],
        "difficulty": question["difficulty"],
        "exercise": public_exercise(exercise),
        "explanation_uz": None,
    }


def placement_start(user, client_id=""):
    client_id = str(client_id or "").strip()[:120]
    session = None
    if client_id:
        session = PlacementSession.objects.filter(
            user=user, client_id=client_id, status=PlacementSession.Status.IN_PROGRESS
        ).first()
    if not session:
        session = PlacementSession.objects.create(user=user, client_id=client_id)
    question = _placement_question_for(session)
    return {
        "ok": True,
        "session_id": session.pk,
        "client_id": session.client_id,
        "answered": session.answered_count,
        "total": PLACEMENT_QUESTIONS_PER_SESSION,
        "question": _placement_payload(question) if question else None,
    }


def placement_answer(user, session_id, question_id, submitted):
    session = PlacementSession.objects.filter(user=user, pk=session_id).first()
    if not session or session.status != PlacementSession.Status.IN_PROGRESS:
        return {"ok": False, "error": _("This placement session is not available.")}
    question = content.get_placement_question(str(question_id))
    if not question or question["id"] in (session.used_question_ids or []):
        return {"ok": False, "error": _("Unknown placement question.")}
    exercise = question["exercise"]
    correct, feedback, _score, _normalized = validate_answer(exercise, submitted)
    counters = dict(session.skill_scores or {})
    skill = counters.setdefault(question["skill"], {"correct": 0, "total": 0})
    skill["total"] += 1
    if correct:
        skill["correct"] += 1
    session.skill_scores = counters
    session.correct_count += int(correct)
    session.answered_count += 1
    used = list(session.used_question_ids or [])
    used.append(question["id"])
    session.used_question_ids = used
    rules = exam_library.PLACEMENT_CONFIG["adaptive_rules"]
    delta = int(rules["correct" if correct else "incorrect"]["delta"])
    session.current_difficulty = max(
        int(rules["min_difficulty"]),
        min(int(rules["max_difficulty"]), session.current_difficulty + delta),
    )
    session.save()

    if session.answered_count >= PLACEMENT_QUESTIONS_PER_SESSION:
        percent = round(session.correct_count / session.answered_count * 100)
        threshold = next(
            item
            for item in exam_library.PLACEMENT_CONFIG["thresholds"]
            if percent <= item["max_score"]
        )
        session.estimated_level = threshold["level"]
        session.score = percent
        session.max_score = 100
        session.status = PlacementSession.Status.COMPLETED
        session.completed_at = timezone.now()
        session.save()
        return {
            "ok": True,
            "correct": correct,
            "feedback": feedback,
            "completed": True,
            "result": placement_result_context(session),
        }

    next_question = _placement_question_for(session)
    return {
        "ok": True,
        "correct": correct,
        "feedback": feedback,
        "completed": False,
        "answered": session.answered_count,
        "total": PLACEMENT_QUESTIONS_PER_SESSION,
        "question": _placement_payload(next_question) if next_question else None,
    }


def placement_result_context(session):
    """Return a JSON-safe placement result (also used by the result template)."""
    return {
        "session": {
            "id": session.pk,
            "estimated_level": session.estimated_level,
            "score": session.score,
            "correct_count": session.correct_count,
            "answered_count": session.answered_count,
            "max_score": session.max_score,
            "started_at": session.started_at.isoformat() if session.started_at else None,
            "completed_at": session.completed_at.isoformat() if session.completed_at else None,
        },
        "estimated_level": session.estimated_level,
        "score": session.score,
        "correct_count": session.correct_count,
        "answered_count": session.answered_count,
        "skill_scores": session.skill_scores or {},
        "limitations_uz": exam_library.PLACEMENT_CONFIG["limitations_uz"],
        "skills": exam_library.PLACEMENT_CONFIG["skills"],
    }


def record_mock_attempt(user, mock_id, answers, elapsed_seconds=0, client_id=""):
    mock = next((item for item in content.MOCK_TESTS if item["id"] == mock_id), None)
    if not mock:
        return {"ok": False, "error": _("Unknown mock test.")}
    client_id = str(client_id or "").strip()[:120]
    if client_id:
        existing = MockAttempt.objects.filter(user=user, client_id=client_id).first()
        if existing:
            return {
                "ok": True,
                "already_saved": True,
                "attempt": existing,
                "score": existing.score,
                "max_score": existing.max_score,
                "correct_count": existing.correct_count,
                "total_count": existing.total_count,
                "xp_awarded": existing.xp_awarded,
            }

    answers = answers if isinstance(answers, dict) else {}
    score = 0
    max_score = 0
    correct_count = 0
    details = []
    for exercise_id in mock["exercise_ids"]:
        exercise = content.get_exercise(exercise_id)
        if not exercise or exercise["type"] not in OBJECTIVE_TYPES:
            continue
        points = int(exercise.get("points", 1))
        max_score += points
        submitted = answers.get(exercise_id, {})
        correct, feedback, result_score, _normalized = validate_answer(exercise, submitted)
        score += result_score
        correct_count += int(correct)
        details.append(
            {
                "exercise_id": exercise_id,
                "correct": correct,
                "score": result_score,
                "feedback": feedback,
            }
        )
    with transaction.atomic():
        attempt = MockAttempt.objects.create(
            user=user,
            mock_id=mock_id,
            client_id=client_id,
            score=score,
            max_score=max_score,
            correct_count=correct_count,
            total_count=len(mock["exercise_ids"]),
            elapsed_seconds=max(0, min(86400, int(elapsed_seconds or 0))),
            answers=answers,
        )
        if grant_xp(user, MOCK_XP, f"english:mock:{mock_id}:{attempt.pk}"):
            attempt.xp_awarded = MOCK_XP
            attempt.save(update_fields=["xp_awarded"])
    register_streak_activity(user)
    evaluate_achievements(user)
    return {
        "ok": True,
        "already_saved": False,
        "attempt": attempt,
        "score": attempt.score,
        "max_score": attempt.max_score,
        "correct_count": attempt.correct_count,
        "total_count": attempt.total_count,
        "details": details,
        "xp_awarded": attempt.xp_awarded,
    }


def public_exam_task(task):
    """Return an exam task with answer-key-free exercise payloads."""
    result = dict(task)
    result["views"] = [
        _public_exercise_view(content.get_exercise(exercise_id))
        for exercise_id in task.get("exercise_ids", [])
        if content.get_exercise(exercise_id)
    ]
    return result


def submit_lab(
    user,
    kind,
    item_id,
    self_score=None,
    checklist=None,
    reflection="",
    elapsed_seconds=0,
    client_id="",
):
    if kind not in SkillLabSubmission.Kind.values:
        return {"ok": False, "error": _("Unknown lab type.")}
    if kind == SkillLabSubmission.Kind.EXAM:
        item = content.get_exam_task(item_id)
    else:
        item = content.get_lab_entry(kind, item_id)
    if not item:
        return {"ok": False, "error": _("Unknown lab task.")}
    allowed = set(item.get("checklist", item.get("self_check", [])))
    selected = [str(value) for value in (checklist or []) if str(value) in allowed]
    score = None
    if self_score is not None and self_score != "":
        try:
            score = int(self_score)
        except (TypeError, ValueError):
            return {"ok": False, "error": _("Choose a self-assessment score from 1 to 5.")}
        if not 1 <= score <= 5:
            return {"ok": False, "error": _("Choose a self-assessment score from 1 to 5.")}
    client_id = str(client_id or "").strip()[:120]
    if client_id:
        existing = SkillLabSubmission.objects.filter(user=user, client_id=client_id).first()
        if existing:
            return {
                "ok": True,
                "already_saved": True,
                "submission_id": existing.pk,
                "xp_awarded": 0,
            }
    submission = SkillLabSubmission.objects.create(
        user=user,
        kind=kind,
        item_id=item_id,
        title=item.get("title", item.get("prompt", ""))[:240],
        level=item.get("level", ""),
        self_score=score,
        checklist=selected,
        reflection=str(reflection or "").strip()[:4000],
        elapsed_seconds=max(0, min(86400, int(elapsed_seconds or 0))),
        client_id=client_id,
    )
    if score:
        grant_xp(user, WRITING_XP, f"english:lab:{item_id}")
    register_streak_activity(user)
    evaluate_achievements(user)
    return {"ok": True, "already_saved": False, "submission_id": submission.pk}


def lab_history(user, kind=None, limit=8):
    rows = SkillLabSubmission.objects.filter(user=user)
    if kind:
        rows = rows.filter(kind=kind)
    return list(rows[:limit])


def analytics_context(user):
    grammar = refresh_grammar_mastery(user)
    mastery_rows = GrammarMastery.objects.filter(user=user)
    mistakes = MistakeEntry.objects.filter(user=user)
    attempts = list(
        ExerciseAttempt.objects.filter(user=user).values_list("is_correct", flat=True)
    )
    placement = PlacementSession.objects.filter(
        user=user, status=PlacementSession.Status.COMPLETED
    ).first()
    writing_history = list(
        SkillLabSubmission.objects.filter(
            user=user,
            kind__in=[SkillLabSubmission.Kind.WRITING, SkillLabSubmission.Kind.EXAM],
        )[:6]
    ) + list(ReflectionSubmission.objects.filter(user=user, kind="writing")[:4])
    revision_areas = []
    for entry in mistakes.filter(resolved=False).order_by("-last_seen_at")[:4]:
        exercise = content.get_exercise(entry.exercise_id) or {}
        revision_areas.append(
            {
                "label": exercise.get("prompt", entry.exercise_id),
                "type": _("Mistake review"),
                "id": entry.exercise_id,
            }
        )
    for row in VocabularyProgress.objects.filter(
        user=user, status=VocabularyProgress.Status.DIFFICULT
    ).order_by("due_date")[:3]:
        word = content.get_word(row.word_id) or {}
        revision_areas.append(
            {
                "label": word.get("word", row.word_id),
                "type": _("Difficult word"),
                "id": row.word_id,
            }
        )
    return {
        "profile": _profile(user),
        "current_level": current_level(user),
        "placement": placement_result_context(placement) if placement else None,
        "grammar": {
            "mastered": sum(1 for row in mastery_rows if row.mastered),
            "total": len(grammar_library.TOPICS),
            "rows": sorted(
                grammar.items(), key=lambda item: item[1]["mastery_score"], reverse=True
            )[:8],
        },
        "vocabulary": vocabulary_summary(user),
        "weekly": weekly_progress(user),
        "accuracy": round(sum(attempts) / len(attempts) * 100) if attempts else None,
        "attempt_count": len(attempts),
        "writing_history": writing_history,
        "mistakes": {
            "open": mistakes.filter(resolved=False).count(),
            "resolved": mistakes.filter(resolved=True).count(),
        },
        "revision_areas": revision_areas[:8],
        "lessons_completed": len(completed_lesson_ids(user)),
    }
