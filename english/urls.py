"""URL configuration for NOVA English Academy."""
from django.urls import path

from . import views

app_name = "english"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("curriculum/", views.curriculum, name="curriculum"),
    path("levels/<str:level_code>/", views.level_detail, name="level_detail"),
    path("courses/<str:course_id>/", views.course_detail, name="course_detail"),
    path("units/<str:unit_id>/", views.unit_detail, name="unit_detail"),
    path("lessons/<str:lesson_id>/", views.lesson_detail, name="lesson_detail"),
    path(
        "lessons/<str:lesson_id>/complete/",
        views.complete_lesson,
        name="complete_lesson",
    ),
    path("exercises/check/", views.exercise_check, name="exercise_check"),
    path("grammar/", views.grammar_master, name="grammar_master"),
    path("grammar/<str:topic_id>/", views.grammar_topic, name="grammar_topic"),
    path("placement/", views.placement_intro, name="placement"),
    path("placement/start/", views.placement_start, name="placement_start"),
    path("placement/answer/", views.placement_answer, name="placement_answer"),
    path("placement/result/<int:session_id>/", views.placement_result, name="placement_result"),
    path("mistakes/", views.mistakes, name="mistakes"),
    path("analytics/", views.analytics, name="analytics"),
    path("daily/", views.daily, name="daily"),
    path("vocabulary/", views.vocabulary, name="vocabulary"),
    path("vocabulary/status/", views.vocabulary_status, name="vocabulary_status"),
    path("vocabulary/review/", views.vocabulary_review, name="vocabulary_review"),
    path("vocabulary/quiz/", views.vocabulary_quiz, name="vocabulary_quiz"),
    path("reflections/", views.reflection_submit, name="reflection_submit"),
    path("ielts/", views.ielts, name="ielts"),
    path("cefr/", views.cefr, name="cefr"),
    path("preparation/<str:kind>/<str:section_id>/", views.exam_section, name="exam_section"),
    path("exam-tasks/<str:task_id>/", views.exam_task, name="exam_task"),
    path("exam-tasks/<str:task_id>/complete/", views.exam_task_complete, name="exam_task_complete"),
    path("writing-lab/", views.writing_lab, name="writing_lab"),
    path("writing-lab/<str:entry_id>/", views.writing_lab_detail, name="writing_lab_detail"),
    path("speaking-lab/", views.speaking_listening_lab, name="speaking_lab"),
    path("lab/<str:kind>/<str:entry_id>/", views.lab_detail, name="lab_detail"),
    path("lab/<str:kind>/<str:entry_id>/submit/", views.lab_submit, name="lab_submit"),
    path("mock-tests/", views.mock_tests, name="mock_tests"),
    path("mock-tests/<str:mock_id>/", views.mock_test_detail, name="mock_test_detail"),
    path("mock-tests/<str:mock_id>/submit/", views.mock_attempt_submit, name="mock_attempt_submit"),
]
