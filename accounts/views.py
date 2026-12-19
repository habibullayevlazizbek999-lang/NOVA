import hashlib

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.core.cache import cache
from django.core.paginator import Paginator
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import gettext
from django.views.decorators.http import require_POST

from achievements.services import evaluate_achievements
from .forms import LoginForm, ProfileEditForm, RegistrationForm, UserEditForm
from .models import ActivityType, Profile, User, log_activity

LOGIN_ATTEMPT_LIMIT = 5
LOGIN_ATTEMPT_WINDOW = 300  # seconds


def _login_attempt_key(request, username):
    """Build a bounded, cache-backend-safe key for one address/username pair."""
    address = (request.META.get("REMOTE_ADDR") or "unknown")[:45]
    normalized = username.strip().lower()[:150]
    digest = hashlib.sha256(
        f"{address}|{normalized}".encode("utf-8", "replace")
    ).hexdigest()[:32]
    return f"nova_login_attempts_{digest}"


def register(request):
    if request.user.is_authenticated:
        return redirect("dashboard:index")
    if request.method == "POST":
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # The login signal would otherwise add a separate "Signed in" event
            # during registration. The view logs the canonical "Joined" event.
            request._nova_skip_login_activity = True
            login(request, user)
            profile, _ = Profile.objects.get_or_create(user=user)
            profile.add_xp(25)
            profile.register_activity()
            log_activity(
                user,
                ActivityType.PROFILE,
                gettext("Joined NOVA"),
                gettext("Account created — welcome aboard"),
            )
            evaluate_achievements(user)
            messages.success(request, gettext("Welcome to NOVA. Your account is ready."))
            next_url = request.POST.get("next") or request.GET.get("next")
            if next_url and url_has_allowed_host_and_scheme(
                next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                return redirect(next_url)
            return redirect("dashboard:index")
    else:
        form = RegistrationForm()
    return render(request, "accounts/register.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard:index")

    attempt_key = None
    if request.method == "POST":
        username = (request.POST.get("username") or "").strip().lower()
        attempt_key = _login_attempt_key(request, username)
        attempts = cache.get(attempt_key, 0)
        if attempts >= LOGIN_ATTEMPT_LIMIT:
            form = LoginForm(request)
            form.cleaned_data = {}
            form.add_error(
                None,
                gettext("Too many sign-in attempts. Try again in a few minutes."),
            )
            return render(
                request,
                "accounts/login.html",
                {"form": form, "login_throttled": True},
                status=429,
            )

        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            cache.delete(attempt_key)
            messages.success(
                request,
                gettext("Welcome back, %(name)s.") % {"name": user.first_name or user.username},
            )
            next_url = request.POST.get("next") or request.GET.get("next")
            if next_url and url_has_allowed_host_and_scheme(
                next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                return redirect(next_url)
            return redirect("dashboard:index")
        if not cache.add(attempt_key, 1, LOGIN_ATTEMPT_WINDOW):
            try:
                cache.incr(attempt_key)
            except ValueError:
                # The key may expire between add() and incr(); start a new window.
                cache.add(attempt_key, 1, LOGIN_ATTEMPT_WINDOW)
    else:
        form = LoginForm(request)
    return render(request, "accounts/login.html", {"form": form})


@require_POST
def logout_view(request):
    logout(request)
    messages.info(request, gettext("You have been signed out."))
    return redirect("core:home")


def public_profile(request, username):
    user = User.objects.filter(username=username.lower()).select_related("profile").first()
    if user is None:
        # Legacy rows created before usernames were normalised still resolve.
        user = User.objects.filter(username__iexact=username).select_related("profile").first()
    if user is None:
        messages.error(request, gettext("That explorer could not be found."))
        return redirect("achievements:leaderboard")
    profile = getattr(user, "profile", None)
    if profile is None:
        profile, _ = Profile.objects.get_or_create(user=user)
    projects = user.projects.filter(status="published").select_related("category")[:6]
    achievements = user.user_achievements.select_related("achievement")[:6]
    return render(
        request,
        "accounts/profile.html",
        {
            "profile_user": user,
            "profile": profile,
            "projects": projects,
            "achievements": achievements,
        },
    )


@login_required
def profile_edit(request):
    user = request.user
    profile, _ = Profile.objects.get_or_create(user=user)
    if request.method == "POST":
        user_form = UserEditForm(request.POST, instance=user)
        profile_form = ProfileEditForm(request.POST, request.FILES, instance=profile)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            log_activity(
                user,
                ActivityType.PROFILE,
                gettext("Profile updated"),
                gettext("Public profile information changed"),
            )
            messages.success(request, gettext("Your profile has been updated."))
            return redirect("accounts:profile", username=user.username)
    else:
        user_form = UserEditForm(instance=user)
        profile_form = ProfileEditForm(instance=profile)
    return render(
        request,
        "accounts/profile_edit.html",
        {"user_form": user_form, "profile_form": profile_form},
    )


@login_required
def activity_feed(request):
    activities = request.user.activities.all()
    paginator = Paginator(activities, 20)
    page = paginator.get_page(request.GET.get("page"))
    return render(request, "accounts/activity.html", {"page": page})
