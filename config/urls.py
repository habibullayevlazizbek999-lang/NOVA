"""Root URL configuration for NOVA."""
from django.conf import settings
from django.conf.urls.i18n import i18n_patterns
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from core import views as core_views

# Global endpoints stay language-neutral so existing clients and crawlers keep
# working. Localised pages use language prefixes (except the default English).
urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/", include("api.urls")),
    path("i18n/setlang/", core_views.set_language, name="set_language"),
    path("health", core_views.health, name="health"),
    path("health/", core_views.health, name="health_slash"),
    path("robots.txt", core_views.robots, name="robots_txt"),
    path("sitemap.xml", core_views.sitemap, name="sitemap_xml"),
]

urlpatterns += i18n_patterns(
    path("accounts/", include("accounts.urls")),
    path("studio/", include("ai_assistant.urls")),
    path("projects/", include("projects.urls")),
    path("dashboard/", include("dashboard.urls")),
    path("english/", include("english.urls")),
    path("leaderboard/", include("achievements.urls")),
    path("", include("core.urls")),
    prefix_default_language=False,
)

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
