"""Forms for the AI Studio web interface."""
from django import forms
from django.utils.translation import gettext_lazy as _


class ConversationTitleForm(forms.Form):
    """Validate a user-supplied conversation title."""

    title = forms.CharField(
        min_length=1,
        max_length=140,
        strip=True,
        label=_("Conversation title"),
        error_messages={
            "required": _("Enter a title."),
            "min_length": _("Title must be between 1 and 140 characters."),
            "max_length": _("Title must be between 1 and 140 characters."),
        },
    )
