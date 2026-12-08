from urllib.parse import urlsplit, urlunsplit
from xml.sax.saxutils import escape as xml_escape

from django.conf import settings
from django.contrib.auth import get_user_model
from django.http import HttpResponse, HttpResponseRedirect, JsonResponse
from django.shortcuts import render
from django.urls import reverse, translate_url
from django.utils import translation
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import gettext, override
from django.views.decorators.http import require_POST

from accounts.models import ActivityType, UserActivity, log_activity
from achievements.models import Achievement, UserAchievement
from ai_assistant.models import Message
from projects.models import Project

from .world_content import public_payload


def _translate_target(url, language):
    """Translate ``url`` without relying on the request's language cookie.

    The language switcher endpoint itself is language-neutral, so LocaleMiddleware
    may activate a language that does not match the prefix in ``next``. Django's
    translate_url() then cannot resolve a prefixed path. Strip the source prefix
    first and translate from the neutral URL under the default language.
    """
    parsed = urlsplit(url)
    path = parsed.path
    for code, _label in settings.LANGUAGES:
        if path == f"/{code}" or path.startswith(f"/{code}/"):
            path = "/" + path[len(code) + 1 :].lstrip("/")
            break
    neutral = urlunsplit(
        (parsed.scheme, parsed.netloc, path, parsed.query, parsed.fragment)
    )
    with override(settings.LANGUAGE_CODE):
        return translate_url(neutral, language)


@require_POST
def set_language(request):
    """Persist a language choice and return the user to the same page."""
    language = request.POST.get("language", "")
    if language not in dict(settings.LANGUAGES):
        language = settings.LANGUAGE_CODE

    next_url = request.POST.get("next") or request.META.get("HTTP_REFERER") or "/"
    if not url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        next_url = "/"

    target = _translate_target(next_url, language)
    response = HttpResponseRedirect(target)
    # Django 5 removed language storage in sessions; the language cookie is the
    # single source of truth and works for both anonymous and signed-in users.
    response.set_cookie(
        settings.LANGUAGE_COOKIE_NAME,
        language,
        max_age=settings.LANGUAGE_COOKIE_AGE,
        path=settings.LANGUAGE_COOKIE_PATH,
        domain=settings.LANGUAGE_COOKIE_DOMAIN,
        secure=settings.LANGUAGE_COOKIE_SECURE,
        httponly=settings.LANGUAGE_COOKIE_HTTPONLY,
        samesite=settings.LANGUAGE_COOKIE_SAMESITE,
    )
    translation.activate(language)
    return response


def home(request):
    stats = {
        "projects": Project.objects.filter(status="published").count(),
        "explorers": get_user_model().objects.count(),
        "badges": Achievement.objects.count(),
        "interactions": UserActivity.objects.count() + Message.objects.count(),
    }
    featured = (
        Project.objects.filter(status="published", featured=True)
        .select_related("owner", "category")
        .order_by("-created_at")[:3]
    )
    if not featured:
        featured = (
            Project.objects.filter(status="published")
            .select_related("owner", "category")
            .order_by("-views")[:3]
        )
    return render(request, "core/home.html", {"stats": stats, "featured": featured})


def world(request):
    if request.user.is_authenticated and not request.session.get("world_visit_logged"):
        log_activity(
            request.user,
            ActivityType.WORLD,
            gettext("Entered the 3D World"),
            gettext("Explored the interactive NOVA environment"),
        )
        request.session["world_visit_logged"] = True
    return render(request, "core/world.html", {"space_content": public_payload()})


def space_hub(request):
    """Personal space experience and deep-space learning hub."""
    if request.user.is_authenticated and not request.session.get("space_hub_visit_logged"):
        log_activity(
            request.user,
            ActivityType.WORLD,
            gettext("Entered the Space Hub"),
            gettext("Opened the personal space learning platform."),
            reverse("core:space_hub"),
        )
        request.session["space_hub_visit_logged"] = True
    return render(request, "core/space.html", {"space_content": public_payload()})


def _site_base(request):
    """Canonical origin for SEO output, with a request-derived local fallback."""
    return (settings.SITE_URL or f"{request.scheme}://{request.get_host()}").rstrip("/")


def health(request):
    """Liveness probe: no authentication, session or database access."""
    return JsonResponse({"status": "ok"})


def robots(request):
    base = _site_base(request)
    lines = ["User-agent: *", "Allow: /"]
    for path in ("accounts", "dashboard", "studio", "api"):
        lines.append(f"Disallow: /{path}/")
        for code, _label in settings.LANGUAGES:
            if code != settings.LANGUAGE_CODE:
                lines.append(f"Disallow: /{code}/{path}/")
    lines.extend(("Disallow: /admin/", "Disallow: /i18n/", "Disallow: /media/"))
    lines.extend(("", f"Sitemap: {base}/sitemap.xml", ""))
    return HttpResponse("\n".join(lines), content_type="text/plain")


def sitemap(request):
    base = _site_base(request)
    paths = ["/", "/projects/", "/leaderboard/"]
    if settings.DEBUG:
        paths.append("/world/")
    paths.append("/space/")

    def localized(path):
        for code, _label in settings.LANGUAGES:
            prefix = "" if code == settings.LANGUAGE_CODE else f"/{code}"
            yield f"{prefix}{path}"

    entries = [(loc, None) for path in paths for loc in localized(path)]
    published = Project.objects.filter(status=Project.Status.PUBLISHED).order_by(
        "-published_at", "-updated_at"
    )
    for project in published:
        with translation.override(settings.LANGUAGE_CODE):
            detail_path = reverse("projects:detail", args=[project.slug])
        lastmod = max(
            (value for value in (project.published_at, project.updated_at) if value),
            default=None,
        )
        stamp = lastmod.date().isoformat() if lastmod else None
        entries.extend((loc, stamp) for loc in localized(detail_path))

    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for loc, lastmod in entries:
        parts.append("<url>")
        parts.append(f"<loc>{xml_escape(base + loc)}</loc>")
        if lastmod:
            parts.append(f"<lastmod>{lastmod}</lastmod>")
        parts.append("</url>")
    parts.append("</urlset>")
    return HttpResponse("".join(parts), content_type="application/xml")
