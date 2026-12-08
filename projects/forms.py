from django import forms
from django.utils.translation import gettext_lazy as _

from .models import Project

MAX_COVER_BYTES = 5 * 1024 * 1024


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = (
            "title",
            "summary",
            "description",
            "category",
            "cover",
            "tags",
            "demo_url",
            "repo_url",
            "difficulty",
            "status",
            "featured",
        )
        widgets = {
            "title": forms.TextInput(attrs={"autocomplete": "off"}),
            "description": forms.Textarea(attrs={"rows": 8}),
            "summary": forms.Textarea(attrs={"rows": 2, "maxlength": 240}),
            "cover": forms.ClearableFileInput(attrs={"accept": "image/*"}),
            "demo_url": forms.URLInput(attrs={"autocomplete": "url"}),
            "repo_url": forms.URLInput(attrs={"autocomplete": "url"}),
        }
        help_texts = {
            "featured": _("Featured projects appear on the home page."),
            "status": _("Drafts are hidden from the public catalog."),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user is None or not user.is_staff:
            self.fields.pop("featured", None)
        for field in self.fields.values():
            classes = field.widget.attrs.get("class", "")
            if not isinstance(field.widget, (forms.CheckboxInput, forms.FileInput)):
                field.widget.attrs["class"] = (classes + " form-control").strip()
            else:
                field.widget.attrs["class"] = (classes + " form-input-special").strip()
            field.widget.attrs.setdefault("placeholder", " ")

    def clean_tags(self):
        tags = [tag.strip() for tag in self.cleaned_data.get("tags", "").split(",") if tag.strip()]
        if len(tags) > 8:
            raise forms.ValidationError(_("Please use at most 8 tags."))
        if any(len(tag) > 32 for tag in tags):
            raise forms.ValidationError(_("Each tag must be 32 characters or fewer."))
        return ", ".join(tags)

    def clean_cover(self):
        cover = self.cleaned_data.get("cover")
        if cover and getattr(cover, "size", 0) > MAX_COVER_BYTES:
            raise forms.ValidationError(_("Cover images must be 5 MB or smaller."))
        return cover


class CommentForm(forms.Form):
    body = forms.CharField(
        min_length=2,
        max_length=2000,
        strip=True,
        widget=forms.Textarea(attrs={"rows": 4, "maxlength": 2000}),
        label=_("Your comment"),
        error_messages={
            "required": _("Write a comment first."),
            "min_length": _("Comments must be at least 2 characters."),
            "max_length": _("Comments must be 2000 characters or fewer."),
        },
    )
