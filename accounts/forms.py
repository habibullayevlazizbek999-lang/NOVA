from PIL import Image, UnidentifiedImageError
from django import forms
from django.contrib.auth.forms import (
    AuthenticationForm,
    PasswordChangeForm,
    PasswordResetForm,
    SetPasswordForm,
    UserCreationForm,
)
from django.utils.translation import gettext_lazy as _

from .models import Profile, User

MAX_AVATAR_BYTES = 3 * 1024 * 1024
MAX_AVATAR_DIMENSION = 4000
ALLOWED_AVATAR_FORMATS = {"PNG", "JPEG", "WEBP", "GIF"}


class StyledFormMixin:
    """Apply a consistent input class to every widget."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")
            field.widget.attrs.setdefault("placeholder", " ")


class RegistrationForm(StyledFormMixin, UserCreationForm):
    email = forms.EmailField(
        required=True,
        label=_("Email"),
        help_text=_("Used for secure password recovery."),
        widget=forms.EmailInput(attrs={"autocomplete": "email"}),
    )

    # Django's bundled catalogs do not translate every auth label into Uzbek,
    # so NOVA owns these strings in its own translation catalogs.
    error_messages = {
        **UserCreationForm.error_messages,
        "username_exists": _("A user with that username already exists."),
    }

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")
        labels = {
            "username": _("Username"),
            "email": _("Email"),
            "password1": _("Password"),
            "password2": _("Password confirmation"),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs["autocomplete"] = "username"
        self.fields["password1"].widget.attrs["autocomplete"] = "new-password"
        self.fields["password2"].widget.attrs["autocomplete"] = "new-password"

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(_("An account with this email already exists."))
        return email


class LoginForm(StyledFormMixin, AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = _("Username")
        self.fields["password"].label = _("Password")
        self.fields["username"].widget.attrs["autocomplete"] = "username"
        self.fields["password"].widget.attrs["autocomplete"] = "current-password"

    def clean(self):
        # User.save() stores usernames in lower case, so match that on login.
        username = self.cleaned_data.get("username")
        if isinstance(username, str):
            self.cleaned_data["username"] = username.strip().lower()
        return super().clean()


class UserEditForm(StyledFormMixin, forms.ModelForm):
    current_password = forms.CharField(
        required=False,
        label=_("Current password"),
        help_text=_("Required only when changing your email address."),
        widget=forms.PasswordInput(attrs={"autocomplete": "current-password"}),
    )

    class Meta:
        model = User
        fields = ("first_name", "last_name", "email")
        labels = {
            "first_name": _("First name"),
            "last_name": _("Last name"),
            "email": _("Email address"),
        }
        widgets = {
            "first_name": forms.TextInput(attrs={"autocomplete": "given-name"}),
            "last_name": forms.TextInput(attrs={"autocomplete": "family-name"}),
            "email": forms.EmailInput(attrs={"autocomplete": "email"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._original_email = self.instance.email.lower()

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError(_("This email is already in use."))
        return email

    def clean(self):
        cleaned = super().clean()
        email = cleaned.get("email")
        if email and email.lower() != self._original_email:
            password = cleaned.get("current_password", "")
            if not password or not self.instance.check_password(password):
                self.add_error(
                    "current_password",
                    _("Enter your current password to change your email address."),
                )
        return cleaned


class ProfileEditForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Profile
        fields = ("avatar", "headline", "bio", "location", "website")
        widgets = {
            "headline": forms.TextInput(attrs={"autocomplete": "off"}),
            "location": forms.TextInput(attrs={"autocomplete": "address-level2"}),
            "website": forms.URLInput(attrs={"autocomplete": "url"}),
            "bio": forms.Textarea(attrs={"rows": 4, "maxlength": 600}),
            "avatar": forms.ClearableFileInput(
                attrs={"accept": "image/png,image/jpeg,image/webp,image/gif"}
            ),
        }
        help_texts = {
            "avatar": _("PNG, JPEG, WebP or GIF up to 3 MB and 4000 × 4000 pixels."),
        }

    def clean_avatar(self):
        avatar = self.cleaned_data.get("avatar")
        if not avatar or not hasattr(avatar, "read"):
            return avatar
        if getattr(avatar, "size", 0) > MAX_AVATAR_BYTES:
            raise forms.ValidationError(_("Avatar images must be 3 MB or smaller."))
        try:
            image = Image.open(avatar)
            image.verify()
            width, height = image.size
            image_format = (image.format or "").upper()
        except (UnidentifiedImageError, OSError, ValueError):
            raise forms.ValidationError(_("Upload a valid PNG, JPEG, WebP or GIF image."))
        finally:
            if hasattr(avatar, "seek"):
                avatar.seek(0)
        if image_format not in ALLOWED_AVATAR_FORMATS:
            raise forms.ValidationError(_("Upload a valid PNG, JPEG, WebP or GIF image."))
        if width > MAX_AVATAR_DIMENSION or height > MAX_AVATAR_DIMENSION:
            raise forms.ValidationError(
                _("Avatar images must be 4000 × 4000 pixels or smaller.")
            )
        return avatar


class NovaPasswordResetForm(StyledFormMixin, PasswordResetForm):
    pass


class NovaSetPasswordForm(StyledFormMixin, SetPasswordForm):
    pass


class NovaPasswordChangeForm(StyledFormMixin, PasswordChangeForm):
    pass
