# NOVA - Ultra Premium AI & 3D Web Platform

NOVA is a full-stack Django application that brings together a real AI Studio,
an interactive Three.js world, a project catalog, gamified achievement logic, and
a documented REST API behind a dark, cinematic interface.

> No fake AI. If `AI_API_KEY` is not configured, the Studio clearly reports that
> it is unavailable and never invents a response.

## Requirements

- Python 3.11+
- pip
- (Optional for production) PostgreSQL and a WSGI server

## Quick start (local development)

```bash
# 1. Create and activate a virtual environment
python -m venv .venv

# Windows (PowerShell)
.venv\Scripts\Activate.ps1

# Windows (cmd)
.venv\Scripts\activate.bat

# macOS / Linux
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Create local environment file
# Windows (PowerShell)
Copy-Item .env.example .env

# macOS / Linux
cp .env.example .env

# Then open .env and set a fresh SECRET_KEY value for local use.
# You can generate one locally with:
python -c "import secrets; print(secrets.token_urlsafe(50))"

# 4. Apply database migrations
python manage.py migrate

# 5. (Optional) Seed local demo data
python manage.py seed_demo

# 6. Run the development server
python manage.py runserver
```

Open <http://127.0.0.1:8000/>.

## Local demo data (`seed_demo`)

The `seed_demo` management command creates local demo users, categories,
projects, achievements, and activity data. It is intended for **local
development only**.

Safety behavior:
- The command refuses to run unless `DEBUG=True` and `ALLOWED_HOSTS` contains
  only local/private hosts.
- It is idempotent: running it again does not duplicate demo data.
- It does not change passwords for existing accounts.

Credentials are **not hardcoded** in source and are **not published** in this
README. When creating new demo accounts, provide passwords explicitly:

```bash
python manage.py seed_demo --admin-password "<your-local-admin-password>" --demo-password "<your-local-demo-password>"
```

You can also provide local values via environment variables before running the
command:

- `NOVA_DEMO_ADMIN_PASSWORD`
- `NOVA_DEMO_PASSWORD`

If passwords are not provided, `seed_demo` generates random local-only passwords
and prints them to the terminal when the accounts are created. Store them
locally if you need them; do not commit them.

Do not run demo seeding on a public or production deployment. If demo data was
ever created in a public environment, remove those demo accounts before going
live.

## Enabling AI

Add AI credentials to your local `.env` file (never commit real keys):

```env
AI_API_KEY=your-real-key
AI_BASE_URL=https://api.openai.com/v1
AI_MODEL=gpt-4o-mini
AI_MAX_TOKENS=700
AI_TIMEOUT=30
```

Notes:
- The key is read **only by Django** on the server.
- The key is never rendered into HTML or sent to the browser.
- Requests are sent server-side to `{AI_BASE_URL}/chat/completions`.
- Without a key, `/studio/message/` and `/api/v1/chat/` return `503` with code
  `ai_not_configured`.

## Architecture

```text
config/         Settings, URLs, WSGI/ASGI (env-driven, PostgreSQL-ready)
core/           Home, 3D World page, shared template context, robots/sitemap
accounts/       Custom user, Profile, UserActivity, auth & profile views
projects/       Categories, Projects, Likes, catalog search/filter, CRUD
dashboard/      Personal stats, activity chart, milestones, quick actions
ai_assistant/   Conversations, Messages, provider service, Studio views
achievements/   Badge definitions, award logic, leaderboard ranking
space/          Personal learning modules and cached NASA Science feed
api/            Django REST Framework endpoints
templates/      Base layout, partials and every page
static/         css/ js/ images/ models/ vendor/ (Three.js + GSAP, local)
media/          User uploads and generated demo covers
```

### Pages

| Route | Description |
| --- | --- |
| `/` | Cinematic home with animated Three.js background |
| `/studio/` | AI chat workspace with saved conversations (auth) |
| `/world/` | Interactive 3D environment with three scene modes |
| `/space/` | Personal space hub, deep-space Galaxy Explorer and Encyclopedia |
| `/dashboard/` | Personal progress and activity (auth) |
| `/projects/` | Searchable, filterable project catalog |
| `/projects/new/` | Publish a project (auth) |
| `/leaderboard/` | Rankings, badges and sorting |
| `/accounts/...` | Register, sign in, profile, settings, activity |
| `/admin/` | Django administration |

### REST API (v1)

Public: `/api/v1/`, `/api/v1/stats/`, `/api/v1/projects/`, `/api/v1/categories/`,
`/api/v1/profiles/`, `/api/v1/achievements/`, `/api/v1/leaderboard/`,
`/api/v1/space/science-feed/`.

Authenticated: `/api/v1/me/`, `/api/v1/activities/`, `/api/v1/my-badges/`,
`/api/v1/conversations/`, `/api/v1/chat/` (POST), plus the seven personal
`/api/v1/space/` endpoints for profile, badges, library, learning events,
tours, daily challenges and analytics.

DRF search/ordering is supported on projects and profiles, with pagination and
per-user throttling. Private querysets are always scoped to `request.user`.

### Public science feed

`/api/v1/space/science-feed/` reads NASA's public Science RSS feed with the
standard library. It validates every item link as HTTPS on `nasa.gov`, strips
HTML from descriptions, and caches the parsed payload for a short TTL with
HTTP `ETag`/`Last-Modified` revalidation. Responses are explicitly labeled
`live`, `cached`, or `fallback`; publication dates come only from NASA and
`fetched_at` records the real retrieval time. If the feed is unavailable, the
last cached copy is served with `stale: true`, otherwise an empty fallback with
`published_at: null` is returned.

## Database & production notes

- SQLite is used when `DATABASE_URL` is empty. Set a PostgreSQL `DATABASE_URL`
  in the environment to switch with no code changes (`psycopg[binary]` is included
  in `requirements.txt`).
- In production set `DEBUG=False`, a strong `SECRET_KEY`, correct
  `ALLOWED_HOSTS`, and `CSRF_TRUSTED_ORIGINS`. Terminate HTTPS (HSTS/secure cookies
  and SSL redirect are enabled automatically when `DEBUG=False`).
- Static files are served with WhiteNoise (`whitenoise.middleware.WhiteNoiseMiddleware`
  + `CompressedStaticFilesStorage`). Run `python manage.py collectstatic --noinput`
  during build/deploy.
- Media uploads currently use local filesystem storage (`MEDIA_ROOT`/`MEDIA_URL`).
  For Render or other ephemeral filesystems, use persistent object storage and
  adjust `STORAGES["default"]` before relying on user uploads in production.
- Three.js and GSAP are vendored in `static/vendor/` so the experience does not
  depend on a CDN at runtime.

### Render deployment (recommended)

This repository includes a `render.yaml` blueprint and is configured for a
Gunicorn + WhiteNoise + PostgreSQL setup.

**Render service settings**
- Runtime: Python 3.11+
- Build command:
  ```bash
  pip install -r requirements.txt && python manage.py collectstatic --noinput
  ```
- Start command:
  ```bash
  gunicorn config.wsgi:application --bind 0.0.0.0:$PORT
  ```

**Separate migration step (controlled; do not run in Build)**
- Exact command:
  ```bash
  python manage.py migrate --noinput
  ```
- When to run: after the build/deploy environment has the correct production env vars
  (especially `DATABASE_URL` and `SECRET_KEY`) and before/at first release traffic.
  Run it manually as a controlled one-off step (Render Shell/one-off job) for the
  same release. Do not run migrations automatically inside the Build Command.

**Required environment variables (Render Dashboard / Blueprint)**
- `SECRET_KEY` = strong random value (Render can generate)
- `DEBUG` = `False`
- `ALLOWED_HOSTS` = your Render host (example: `your-service.onrender.com`)
- `CSRF_TRUSTED_ORIGINS` = full HTTPS origin (example: `https://your-service.onrender.com`)
- `DATABASE_URL` = Render PostgreSQL connection string

**Optional environment variables**
- `AI_API_KEY`, `AI_BASE_URL`, `AI_MODEL`, `AI_MAX_TOKENS`, `AI_TIMEOUT` (AI Studio)
- `SITE_URL` = `https://your-domain` (canonical URLs/sitemap/robots)

**Notes**
- Do not commit `.env` or real secrets.
- Do not run `seed_demo` on public/production deployments.
- Media uploads use the current local filesystem storage backend (`MEDIA_ROOT`/`media`).
  Render's ephemeral filesystem does not guarantee persistent media files across
  deploys/restarts; use persistent object storage before relying on production uploads.
- After deploy and migration, verify `/health` and main pages before announcing.

### Production deployment checklist

- Generate a fresh `SECRET_KEY` at deploy time and inject it through a secret
  manager/environment. Never commit `.env`.
- Do not use local demo credentials in production. If demo data was ever seeded
  on a public environment, remove those demo accounts before going live.
- Set `DEBUG=False`, the real `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, and
  `SITE_URL=https://your-domain` (canonical origin for canonical links, hreflang,
  `robots.txt`, and the sitemap).
- The reverse proxy must forward `X-Forwarded-Proto: https`; HSTS, secure cookies,
  and SSL redirect are enabled automatically when `DEBUG=False`.
- Run `collectstatic` during build. Run migrations as a separate controlled step (`python manage.py migrate --noinput`) before serving new release traffic. Serve with Gunicorn.
- Use a shared cache backend for multi-worker rate limiting; Django's default
  local-memory cache is suitable for development only.
- Operational endpoints are language-neutral: `GET /health` (or `/health/`) is an
  unauthenticated liveness probe with no database access, `/robots.txt` advertises
  the sitemap and disallows private routes in every language, and `/sitemap.xml`
  emits absolute URLs with `lastmod` values for published projects.

## Multilingual UI

English is the default at unprefixed routes; Uzbek and Russian use `/uz/` and
`/ru/` prefixes. The language switcher posts to `/i18n/setlang/` and keeps the
user on the same page.

Translation catalogs are maintained without GNU `gettext` tools:

```bash
python scripts/extract_translations.py   # refresh locale/msgids.json
python scripts/compile_catalogs.py       # write .po and .mo catalogs
```

Restart the development server after recompiling catalogs.

## Repository hygiene

- `.env` is ignored by Git and must never be committed. Only `.env.example`
  (placeholders, no real values) is tracked.
- No API keys or tokens live in the codebase. `AI_API_KEY` is read server-side
  from the environment.
- Demo seed credentials are not hardcoded in source; use local CLI/env inputs or
  the command's generated local-only passwords.
- Local SQLite databases, collected static files, uploaded media, caches, and
  coverage reports are excluded through `.gitignore`.

## Verification

```bash
python manage.py check
python manage.py check --deploy          # local-only warnings expected when DEBUG=True
python manage.py makemigrations --check --dry-run
python manage.py migrate --check
python manage.py test
```

`check --deploy` flags settings that are deliberately relaxed for local
development (for example `DEBUG=True`). Run it again with `DEBUG=False` and real
`ALLOWED_HOSTS` before deploying.
