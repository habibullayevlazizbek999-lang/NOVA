"""Central settings for NOVA.

Configuration is environment-driven: the same codebase runs on local SQLite
and on PostgreSQL in production by setting DATABASE_URL.
"""
from pathlib import Path

import environ

BASE_DIR = Path(__file__).resolve().parent.parent

env = environ.Env(
    DEBUG=(bool, False),
    ALLOWED_HOSTS=(list, ["localhost", "127.0.0.1"]),
    CSRF_TRUSTED_ORIGINS=(list, []),
    AI_BASE_URL=(str, "https://api.openai.com/v1"),
    AI_MODEL=(str, "gpt-4o-mini"),
    AI_MAX_TOKENS=(int, 700),
    AI_TIMEOUT=(int, 30),
    # Optional: comma-separated local/LAN host(s) allowed only when DEBUG=True.
    # Example: 192.168.1.10 (do not use "*").
    DEV_LAN_HOSTS=(list, []),
)
env.read_env(BASE_DIR / ".env")

# Require an explicit secret. .env.example ships a placeholder for local setup;
# production deployments must provide their own value.
SECRET_KEY = env("SECRET_KEY")
DEBUG = env("DEBUG")
ALLOWED_HOSTS = env.list("ALLOWED_HOSTS", default=["localhost", "127.0.0.1", "testserver"])
if not DEBUG:
    ALLOWED_HOSTS = [host for host in ALLOWED_HOSTS if host != "testserver"]
CSRF_TRUSTED_ORIGINS = env.list("CSRF_TRUSTED_ORIGINS", default=[])

# Local development only: optionally allow extra LAN host(s) (e.g. your
# machine's Wi-Fi IP) so a phone on the same LAN can reach the dev server.
# Configure via DEV_LAN_HOSTS env/config (comma-separated). Never hardcode a
# personal IP in source. Gated on DEBUG so production host restrictions are
# never widened; wildcard "*" is never added.
if DEBUG:
    for host in env.list("DEV_LAN_HOSTS", default=[]):
        host = host.strip()
        if host and host != "*" and host not in ALLOWED_HOSTS:
            ALLOWED_HOSTS.append(host)

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "core",
    "accounts",
    "projects",
    "dashboard",
    "ai_assistant",
    "achievements",
    "space",
    "english",
    "api",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "core.context.nova_context",
                "core.context.language_context",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

# --- Database ---------------------------------------------------------------
DATABASE_URL = env("DATABASE_URL", default="")
if DATABASE_URL:
    DATABASES = {"default": env.db_url("DATABASE_URL")}
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# --- Authentication ---------------------------------------------------------
AUTH_USER_MODEL = "accounts.User"
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]
LOGIN_URL = "accounts:login"
LOGIN_REDIRECT_URL = "dashboard:index"
LOGOUT_REDIRECT_URL = "core:home"
PASSWORD_RESET_TIMEOUT = 3600

# Local development prints reset links to the console. Deployments can provide
# a real backend through the environment without changing application code.
EMAIL_BACKEND = env(
    "EMAIL_BACKEND", default="django.core.mail.backends.console.EmailBackend"
)
DEFAULT_FROM_EMAIL = env("DEFAULT_FROM_EMAIL", default="NOVA <no-reply@nova.local>")

# --- Internationalisation ---------------------------------------------------
# English is the default (unprefixed) language. Uzbek and Russian use URL
# prefixes (/uz/, /ru/) so every language has crawlable, shareable URLs.
LANGUAGE_CODE = "en"
LANGUAGES = [
    ("en", "English"),
    ("uz", "Oʻzbekcha"),
    ("ru", "Русский"),
]
LOCALE_PATHS = [BASE_DIR / "locale"]
LANGUAGE_COOKIE_NAME = "nova_language"
LANGUAGE_COOKIE_HTTPONLY = True
LANGUAGE_COOKIE_SAMESITE = "Lax"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

# --- Static & media ---------------------------------------------------------
STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedStaticFilesStorage"},
}

# --- Django REST Framework --------------------------------------------------
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.SessionAuthentication",
        "rest_framework.authentication.BasicAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticatedOrReadOnly"],
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 12,
    "DEFAULT_FILTER_BACKENDS": [
        "rest_framework.filters.SearchFilter",
        "rest_framework.filters.OrderingFilter",
    ],
    "DEFAULT_THROTTLE_CLASSES": [
        "rest_framework.throttling.UserRateThrottle",
        "rest_framework.throttling.AnonRateThrottle",
    ],
    "DEFAULT_THROTTLE_RATES": {"user": "120/min", "anon": "30/min"},
}

# --- AI service (read only on the server) -----------------------------------
AI_API_KEY = env("AI_API_KEY", default="")
AI_BASE_URL = env("AI_BASE_URL")
AI_MODEL = env("AI_MODEL")
AI_MAX_TOKENS = env("AI_MAX_TOKENS")
AI_TIMEOUT = env("AI_TIMEOUT")

# --- Public science feed ----------------------------------------------------
# Plain, reviewed constants: the feed is public and needs no credentials.
SCIENCE_FEED_URL = "https://science.nasa.gov/feed/"
SCIENCE_FEED_CACHE_KEY = "nova:science-feed:v1"
SCIENCE_FEED_CACHE_TTL = 900
SCIENCE_FEED_TIMEOUT = 8
SCIENCE_FEED_ENABLED = True
SCIENCE_FEED_MAX_ITEMS = 4

# --- Canonical site metadata ------------------------------------------------
# Optional HTTPS origin used by canonical links, hreflang, robots and sitemap.
# Leave empty in local development; production should set e.g. https://example.com.
SITE_URL = env("SITE_URL", default="").strip().rstrip("/")

# --- Security hardening -----------------------------------------------------
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"
SESSION_COOKIE_HTTPONLY = True
# Page scripts read the token from the rendered form, not from the cookie.
CSRF_COOKIE_HTTPONLY = True
if not DEBUG:
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
