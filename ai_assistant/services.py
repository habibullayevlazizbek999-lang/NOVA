"""AI service seam.

IMPORTANT: this build intentionally contains **no external AI API
integration**. The provider-facing function keeps a stable signature so a real
adapter can be added later, but today it fails loudly and never calls the
network, fabricates an answer, or reads a key into the browser.

Demo interactions live entirely in the browser and are always labelled as demo.
"""
from django.conf import settings
from django.utils.translation import gettext

SYSTEM_PROMPT = (
    "You are NOVA, a precise and thoughtful assistant embedded in a premium "
    "technology platform. Be clear, concise and genuinely helpful. Never claim "
    "to have taken actions you did not take."
)

# Reserved for the future integration step. No outbound provider code exists in
# this build, so this switch is deliberately False and cannot be flipped from
# the environment.
PROVIDER_ENABLED = False


class AIConfigurationError(Exception):
    """The real provider path is not available in this build."""


class AIProviderError(Exception):
    """Kept for API compatibility with the future provider adapter."""

    def __init__(self, message, status=502, code="ai_provider_error"):
        super().__init__(message)
        self.status = status
        self.code = code


def is_configured():
    """Return True only when a real provider is available.

    External calls are disabled in this build. Keeping this as the single
    source of truth means templates, forms, the web UI and the REST API cannot
    drift into claiming that AI is connected.
    """
    return bool(PROVIDER_ENABLED and settings.AI_API_KEY and str(settings.AI_API_KEY).strip())


def is_demo_available():
    """Demo mode is always available and never touches the network."""
    return True


def complete(messages):  # pragma: no cover - defensive seam, no real API yet
    """Stable integration seam. Raises instead of making an outbound request."""
    raise AIConfigurationError(
        gettext(
            "External AI provider calls are disabled in this build. "
            "Use Demo mode to explore the interface."
        )
    )
