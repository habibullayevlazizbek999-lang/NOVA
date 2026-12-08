"""Web views for the AI Studio interface."""
import json

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.http import JsonResponse
from django.shortcuts import render
from django.urls import reverse
from django.utils.translation import gettext
from django.views.decorators.http import require_POST

from accounts.models import ActivityType, log_activity
from achievements.services import evaluate_achievements, register_streak_activity
from .chat import ConversationAccessError, rate_limited, send_message
from .forms import ConversationTitleForm
from .models import Conversation
from .services import (
    AIConfigurationError,
    AIProviderError,
    is_configured,
    is_demo_available,
)

TITLE_MAX_LENGTH = 140


def _studio_context(user, query=""):
    conversations = user.conversations.annotate(
        message_count=Count("messages")
    ).order_by("-updated_at")
    if query:
        conversations = conversations.filter(Q(title__icontains=query))
    return conversations


def _json_body(request):
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return None, JsonResponse(
            {"error": gettext("Invalid JSON body.")}, status=400
        )
    if not isinstance(payload, dict):
        return None, JsonResponse(
            {"error": gettext("Invalid JSON body.")}, status=400
        )
    return payload, None


def _conversation_id(value):
    """Accept positive integers (or digit strings) without silent truncation."""
    if value in (None, ""):
        return None, None
    if isinstance(value, bool):
        return None, JsonResponse(
            {"error": gettext("Invalid conversation.")}, status=400
        )
    if isinstance(value, int) and value > 0:
        return value, None
    if isinstance(value, str) and value.isdigit() and int(value) > 0:
        return int(value), None
    return None, JsonResponse(
        {"error": gettext("Invalid conversation.")}, status=400
    )


@login_required
def studio(request):
    query = request.GET.get("q", "").strip()[:100]
    conversations = list(_studio_context(request.user, query))
    active_id = request.GET.get("c", "")
    active = None
    messages = []
    if active_id.isdigit():
        active = next(
            (item for item in conversations if item.id == int(active_id)), None
        )
    if active is None:
        active = conversations[0] if conversations else None
    if active:
        messages = list(active.messages.select_related("user").all())
    return render(
        request,
        "ai_assistant/studio.html",
        {
            "conversations": conversations,
            "active": active,
            "messages": messages,
            "query": query,
            "ai_configured": is_configured(),
            "ai_model": settings.AI_MODEL if is_configured() else "",
            "demo_available": is_demo_available(),
        },
    )


@login_required
@require_POST
def new_conversation(request):
    conversation = Conversation.objects.create(
        user=request.user,
        title=gettext("New conversation"),
        model="",
    )
    return JsonResponse(
        {
            "id": conversation.id,
            "url": f"{reverse('ai_assistant:studio')}?c={conversation.id}",
            "title": conversation.title,
        }
    )


@login_required
@require_POST
def rename_conversation(request, pk):
    payload, error = _json_body(request)
    if error:
        return error
    form = ConversationTitleForm(data=payload)
    if not form.is_valid():
        return JsonResponse(
            {"error": form.errors["title"][0]}, status=400
        )
    title = form.cleaned_data["title"]
    conversation = Conversation.objects.filter(pk=pk, user=request.user).first()
    if conversation is None:
        return JsonResponse({"error": gettext("Conversation not found.")}, status=404)
    conversation.title = title
    conversation.save(update_fields=["title", "updated_at"])
    return JsonResponse({"id": conversation.id, "title": conversation.title})


@login_required
@require_POST
def delete_conversation(request, pk):
    conversation = Conversation.objects.filter(pk=pk, user=request.user).first()
    if not conversation:
        return JsonResponse({"error": gettext("Conversation not found.")}, status=404)
    conversation.delete()
    return JsonResponse({"deleted": True, "id": pk})


@login_required
@require_POST
def send(request):
    """JSON endpoint used by the Studio UI.

    External provider calls are disabled in this build; this endpoint keeps the
    real backend seam and returns an explicit 503 so the UI can never pretend
    that a model answered.
    """
    payload, error = _json_body(request)
    if error:
        return error

    content = payload.get("message")
    if not isinstance(content, str):
        return JsonResponse(
            {"error": gettext("Message must be text.")}, status=400
        )
    content = content.strip()
    if not content or len(content) > 4000:
        return JsonResponse(
            {
                "error": gettext(
                    "Message must be between 1 and 4000 characters."
                )
            },
            status=400,
        )

    if rate_limited(request.user):
        return JsonResponse(
            {
                "error": gettext("Slow down a moment — message limit reached."),
                "code": "rate_limited",
            },
            status=429,
        )

    conv_id, error = _conversation_id(payload.get("conversation_id"))
    if error:
        return error
    conversation = None
    if conv_id is not None:
        conversation = Conversation.objects.filter(
            pk=conv_id, user=request.user
        ).first()
        if conversation is None:
            return JsonResponse(
                {"error": gettext("Conversation not found.")}, status=404
            )

    try:
        conversation, assistant, usage = send_message(
            request.user, content, conversation
        )
    except AIConfigurationError as exc:
        return JsonResponse(
            {
                "error": str(exc),
                "code": "ai_not_configured",
                "message": gettext(
                    "External AI calls are disabled in this build. Demo replies "
                    "are scripted locally and are never saved as AI responses."
                ),
            },
            status=503,
        )
    except ConversationAccessError as exc:
        return JsonResponse({"error": str(exc)}, status=403)
    except AIProviderError as exc:
        return JsonResponse({"error": str(exc), "code": exc.code}, status=exc.status)
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)

    log_activity(
        request.user,
        ActivityType.AI,
        gettext("AI Studio exchange"),
        gettext("Sent a message in “%(title)s”") % {"title": conversation.title[:60]},
        f"{reverse('ai_assistant:studio')}?c={conversation.id}",
    )
    register_streak_activity(request.user)
    evaluate_achievements(request.user)
    return JsonResponse(
        {
            "reply": assistant.content,
            "conversation_id": conversation.id,
            "message_id": assistant.id,
            "usage": usage,
            "created_at": assistant.created_at.isoformat(),
        }
    )
