"""Conversation orchestration shared by the web UI and REST API.

External provider integration is intentionally disabled in this build. The
orchestration, validation, rate limiting and persistence seam is kept intact so
a real adapter can be connected later without changing callers.
"""
from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.utils import timezone
from django.utils.translation import gettext

from .models import Conversation, Message
from .services import (
    SYSTEM_PROMPT,
    AIConfigurationError,
    complete,
    is_configured,
)

HISTORY_LIMIT = 16
MESSAGE_RATE_LIMIT = 12  # messages per rolling minute per user


class ConversationAccessError(Exception):
    pass


def rate_limited(user):
    """Return True when ``user`` has hit the shared rolling-minute limit."""
    one_minute_ago = timezone.now() - timedelta(minutes=1)
    return (
        user.messages.filter(
            role=Message.Role.USER, created_at__gte=one_minute_ago
        ).count()
        >= MESSAGE_RATE_LIMIT
    )


def _history(conversation):
    recent = conversation.messages.order_by("-created_at").values("role", "content")[:HISTORY_LIMIT]
    return [{"role": item["role"], "content": item["content"]} for item in reversed(list(recent))]


def send_message(user, content, conversation=None):
    """Persist a complete turn only after the provider seam succeeds.

    Because ``complete`` is disabled in this build, no messages are written by
    this function today. The transactional structure is preserved for the
    future integration step and guarantees that a rejected provider call can
    never leave a half-saved conversation behind.
    """
    if not is_configured():
        raise AIConfigurationError(gettext("AI is not configured on this server."))

    if conversation is not None and conversation.user_id != user.id:
        raise ConversationAccessError(gettext("This conversation belongs to another user."))

    if not isinstance(content, str):
        raise ValueError(gettext("Message must be text."))
    content = content.strip()
    if not content:
        raise ValueError(gettext("Message cannot be empty."))

    first_turn = True
    history = []
    if conversation is not None:
        first_turn = not conversation.messages.filter(role=Message.Role.USER).exists()
        history = _history(conversation)

    payload = (
        [{"role": "system", "content": SYSTEM_PROMPT}]
        + history
        + [{"role": "user", "content": content}]
    )

    # The seam raises before any write while external calls are disabled.
    reply, usage = complete(payload)

    with transaction.atomic():
        if conversation is None:
            conversation = Conversation.objects.create(
                user=user,
                title=gettext("New conversation"),
                model=settings.AI_MODEL,
            )
        Message.objects.create(
            conversation=conversation,
            user=user,
            role=Message.Role.USER,
            content=content,
        )
        if first_turn:
            conversation.title = content[:60] + ("…" if len(content) > 60 else "")
            conversation.model = settings.AI_MODEL

        assistant = Message.objects.create(
            conversation=conversation,
            user=user,
            role=Message.Role.ASSISTANT,
            content=reply,
        )
        conversation.updated_at = timezone.now()
        conversation.save(update_fields=["title", "model", "updated_at"])

    return conversation, assistant, usage
