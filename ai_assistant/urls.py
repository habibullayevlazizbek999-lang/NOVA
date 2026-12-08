from django.urls import path

from . import views

app_name = "ai_assistant"

urlpatterns = [
    path("", views.studio, name="studio"),
    path("conversations/new/", views.new_conversation, name="new_conversation"),
    path(
        "conversations/<int:pk>/rename/",
        views.rename_conversation,
        name="rename_conversation",
    ),
    path(
        "conversations/<int:pk>/delete/",
        views.delete_conversation,
        name="delete_conversation",
    ),
    path("message/", views.send, name="send"),
]
