"""Idempotent demo data generator (LOCAL DEVELOPMENT ONLY).

Usage:
  python manage.py seed_demo
  python manage.py seed_demo --admin-password "<value>" --demo-password "<value>"

Creates an admin, member accounts, categories, achievements, ~12 projects,
badges and realistic activity history. Safe to run more than once.

Demo credentials are not hardcoded in source. Provide passwords via CLI args
or NOVA_DEMO_ADMIN_PASSWORD / NOVA_DEMO_PASSWORD environment variables; if
omitted, a random local-only password is generated and printed once.

The command refuses to run unless the active configuration is unmistakably a
local development environment (DEBUG on and only local/private hosts allowed).
"""
import ipaddress
import os
import random
import secrets
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone
from django.utils.translation import gettext
from PIL import Image, ImageDraw

from accounts.models import ActivityType, User, UserActivity
from achievements.models import Achievement, UserAchievement
from achievements.services import evaluate_achievements
from projects.models import Category, Project

ADMIN_EMAIL = "admin@nova.dev"
ADMIN_PASSWORD_ENV = "NOVA_DEMO_ADMIN_PASSWORD"
DEMO_PASSWORD_ENV = "NOVA_DEMO_PASSWORD"

CATEGORIES = [
    ("Artificial Intelligence", "ai", "neural", "#6d8cff", "Models, agents and intelligent interfaces."),
    ("3D & Spatial", "spatial-3d", "cube", "#a071ff", "Immersive worlds and real-time graphics."),
    ("Web Engineering", "web-engineering", "code", "#35d6c3", "Fast, resilient systems for the modern web."),
    ("Design Systems", "design-systems", "layers", "#ff8a6b", "Interfaces with a distinct visual language."),
    ("Data & Research", "data-research", "chart", "#f2c14e", "Turning signal into understanding."),
    ("Interactive Arts", "interactive-arts", "sparkle", "#ff6fb5", "Experiences at the edge of art and code."),
]

ACHIEVEMENTS = [
    ("first-light", "First Light", "Earn your first 100 XP on NOVA.", "sparkle", "bronze", "xp", 100, 40),
    ("architect", "Architect", "Publish your first project.", "cube", "bronze", "projects", 1, 60),
    ("archivist", "Archivist", "Publish five projects.", "layers", "silver", "projects", 5, 140),
    ("conversation-starter", "First Contact", "Start an AI Studio conversation.", "chat", "bronze", "conversations", 1, 50),
    ("deep-thinker", "Deep Thinker", "Exchange 25 messages in AI Studio.", "brain", "gold", "messages", 25, 180),
    ("momentum", "Momentum", "Keep a 3-day activity streak.", "bolt", "silver", "streak", 3, 100),
    ("curator", "Curator", "Earn three achievement badges.", "trophy", "gold", "achievements", 3, 120),
    ("luminous", "Luminous", "Reach 1,000 XP.", "star", "platinum", "xp", 1000, 250),
]

MEMBERS = [
    ("aria", "Aria", "Vance", "Creative technologist", "Building calm interfaces for complex machines.", "London", 1480, 6),
    ("kai", "Kai", " Nakamura", "Real-time graphics engineer", "Shaders, particles and impossible geometries.", "Tokyo", 1240, 4),
    ("lena", "Lena", "Fischer", "AI product designer", "Making intelligent tools feel human.", "Berlin", 980, 5),
    ("ravi", "Ravi", "Mehta", "Systems architect", "Distributed systems, elegant abstractions.", "Bengaluru", 760, 3),
    ("mira", "Mira", "Santos", "Research lead", "Exploring how people and models collaborate.", "Lisbon", 540, 2),
]

PROJECTS = [
    ("Neural Loom", "A generative weaving engine that turns prompts into intricate procedural textile patterns.", "A real-time canvas where language guides a procedural loom. Each prompt is embedded, clustered and translated into warp and weft instructions rendered with WebGL instancing.", "ai", "PyTorch, WebGL, GSAP", "advanced", True),
    ("Aurora Field", "An atmospheric particle world with volumetric light and interactive weather systems.", "A GPU particle field of 120,000 points driven by curl noise, with a lightweight desktop fallback and touch-friendly mobile controls.", "spatial-3d", "Three.js, GLSL, Rust", "advanced", True),
    ("Atlas UI", "A composable design system built for data-dense product interfaces.", "Tokens, primitives and documentation in one place. Every component ships with accessibility notes, dark-first theming and zero runtime CSS.", "design-systems", "TypeScript, CSS, Storybook", "intermediate", True),
    ("Signal Garden", "An audio-reactive garden where each plant grows from a live soundscape.", "Frequency bands control branching algorithms. The system runs entirely in the browser using the Web Audio API and shader-based foliage.", "interactive-arts", "Web Audio, Three.js", "advanced", False),
    ("Prism Search", "Semantic search over research papers with an explainable relevance map.", "Embeddings are indexed locally, then projected into a 2D constellation so researchers can see why a result matched.", "data-research", "Python, FAISS, D3", "intermediate", False),
    ("Helios Dashboard", "A monitoring console that turns operational metrics into a calm narrative.", "Live streams are aggregated into a single health score with annotated anomalies and progressive disclosure of raw events.", "web-engineering", "Django, Redis, Charts", "intermediate", False),
    ("Echo Chamber", "A spatial audio installation that remembers every visitor's movement.", "Presence is tracked with depth sensors and mapped into a generative score. No two visits produce the same composition.", "interactive-arts", "TouchDesigner, Python", "advanced", False),
    ("Orbit Lab", "An interactive orbital mechanics sandbox for teaching physics visually.", " learners can tune mass and velocity, then watch trajectories solve live. Built with a fixed-step integrator and canvas rendering.", "spatial-3d", "Canvas, JavaScript", "beginner", False),
    ("Lexicon", "A writing companion that maps argument structure without rewriting your voice.", "The tool highlights claims, evidence and gaps, offering structural feedback rather than generated prose.", "ai", "NLP, Django, React", "intermediate", False),
    ("Northstar", "A lightweight feature flag service with progressive rollout controls.", "Rules are evaluated at the edge with deterministic bucketing, audit logs and an emergency kill switch.", "web-engineering", "Go, Postgres, Redis", "advanced", False),
    ("Chromatic", "A colour system explorer that simulates perception under different lighting.", "Designers can preview palettes under daylight, warm indoor and low-vision simulations, then export accessible tokens.", "design-systems", "Colour science, SVG", "beginner", False),
    ("Tidepool", "A collaborative notebook for oceanographic field teams working offline.", "Conflict-free sync keeps observations from multiple boats consistent, even after days without connectivity.", "data-research", "CRDTs, SQLite, Leaflet", "intermediate", False),
]


def _make_cover(index, category_color):
    """Generate a deterministic abstract PNG cover image."""
    cover_dir = Path(settings.MEDIA_ROOT) / "covers"
    cover_dir.mkdir(parents=True, exist_ok=True)
    filename = f"nova-cover-{index + 1}.png"
    path = cover_dir / filename
    if path.exists():
        return f"covers/{filename}"

    width, height = 1200, 675
    base = Image.new("RGBA", (width, height), (5, 10, 24, 255))
    draw = ImageDraw.Draw(base)
    rng = random.Random(index * 97 + 13)

    # Vertical gradient from deep navy to a category-tinted horizon.
    r, g, b = _hex_to_rgb(category_color)
    for y in range(height):
        ratio = y / height
        draw.line(
            [(0, y), (width, y)],
            fill=(int(7 + r * 0.16 * ratio), int(12 + g * 0.16 * ratio), int(28 + b * 0.22 * ratio), 255),
        )

    # Layered translucent rings and shards.
    for i in range(7):
        cx = rng.randint(150, width - 150)
        cy = rng.randint(100, height - 100)
        radius = rng.randint(90, 310)
        draw.ellipse(
            [cx - radius, cy - radius, cx + radius, cy + radius],
            outline=(r, g, b, rng.randint(35, 95)),
            width=rng.randint(2, 5),
        )
    for i in range(5):
        x = rng.randint(0, width)
        points = [(x, 0), (x + rng.randint(80, 260), height // 2), (x - rng.randint(40, 180), height)]
        draw.polygon(points, fill=(r, g, b, rng.randint(8, 22)))

    for i in range(90):
        x, y = rng.randint(0, width), rng.randint(0, height)
        size = rng.choice([1, 1, 2, 2, 3])
        draw.ellipse([x, y, x + size, y + size], fill=(220, 235, 255, rng.randint(50, 180)))

    base.convert("RGB").save(path, "PNG", optimize=True)
    return f"covers/{filename}"


def _hex_to_rgb(value):
    value = value.lstrip("#")
    return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4))


_LOCAL_HOST_NAMES = {"localhost", "testserver", "::1"}


def _is_local_host(host):
    """True for loopback/private hosts, False for any deployable host name."""
    host = host.strip()
    if host in _LOCAL_HOST_NAMES:
        return True
    if host.startswith(".") and host[1:] in _LOCAL_HOST_NAMES:
        return True
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        return False  # A DNS name means a real deployment target.
    return address.is_loopback or address.is_private or address.is_link_local


def _assert_local_demo_environment():
    """Block demo seeding whenever the configuration could be production."""
    if not settings.DEBUG:
        raise CommandError(
            "seed_demo is disabled: DEBUG=False indicates a production or "
            "production-like environment. Demo accounts use publicly known "
            "passwords and must never be created there. Run this command only "
            "on a local development machine."
        )
    public_hosts = [host for host in settings.ALLOWED_HOSTS if not _is_local_host(host)]
    if public_hosts:
        raise CommandError(
            "seed_demo is disabled: ALLOWED_HOSTS contains non-local host(s): "
            + ", ".join(public_hosts)
            + ". Demo accounts with known passwords are allowed only for local "
            "development (localhost, loopback or private LAN addresses)."
        )


def _resolve_demo_password(cli_value, env_name):
    """Return a demo password from CLI/env, or generate a local random one."""
    value = (cli_value or os.environ.get(env_name) or "").strip()
    generated = False
    if not value:
        value = secrets.token_urlsafe(12)
        generated = True
    return value, generated


class Command(BaseCommand):
    help = "Populate NOVA with idempotent demonstration data."

    def add_arguments(self, parser):
        parser.add_argument(
            "--admin-password",
            dest="admin_password",
            help=f"Admin password for a newly created demo admin (or env {ADMIN_PASSWORD_ENV}).",
        )
        parser.add_argument(
            "--demo-password",
            dest="demo_password",
            help=f"Password for newly created demo members (or env {DEMO_PASSWORD_ENV}).",
        )

    def handle(self, *args, **options):
        _assert_local_demo_environment()
        self.stdout.write("Seeding NOVA demonstration data...")

        admin_password, admin_generated = _resolve_demo_password(
            options.get("admin_password"), ADMIN_PASSWORD_ENV
        )
        demo_password, demo_generated = _resolve_demo_password(
            options.get("demo_password"), DEMO_PASSWORD_ENV
        )

        admin, created = User.objects.get_or_create(
            username="nova_admin",
            defaults={
                "email": ADMIN_EMAIL,
                "first_name": "Nova",
                "last_name": "Admin",
                "role": User.Role.ADMIN,
                "is_staff": True,
                "is_superuser": True,
            },
        )
        if created:
            admin.set_password(admin_password)
            admin.save()
            admin_profile = admin.profile
            admin_profile.refresh_from_db()
            admin_profile.headline = "Platform administrator"
            admin_profile.xp = 2100
            admin_profile.save()
            src = "generated" if admin_generated else "provided"
            self.stdout.write(f"  admin created: nova_admin / {admin_password} ({src})")
        else:
            self.stdout.write("  admin exists: nova_admin (password unchanged)")

        categories = {}
        for name, slug, icon, accent, description in CATEGORIES:
            category, _ = Category.objects.get_or_create(
                slug=slug,
                defaults={"name": name, "icon": icon, "accent": accent, "description": description},
            )
            categories[slug] = category

        for achievement in ACHIEVEMENTS:
            code, name, description, icon, tier, criteria, value, reward = achievement
            Achievement.objects.get_or_create(
                code=code,
                defaults={
                    "name": name, "description": description, "icon": icon, "tier": tier,
                    "criteria_type": criteria, "criteria_value": value, "xp_reward": reward,
                    "sort_order": ACHIEVEMENTS.index(achievement),
                },
            )

        members = []
        created_members = 0
        for username, first, last, headline, bio, location, xp, streak in MEMBERS:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    "email": f"{username}@nova.dev",
                    "first_name": first.strip(),
                    "last_name": last.strip(),
                    "role": User.Role.CREATOR,
                },
            )
            if created:
                user.set_password(demo_password)
                user.save()
                created_members += 1
            profile = user.profile
            profile.refresh_from_db()
            if created:
                profile.headline = headline
                profile.bio = bio
                profile.location = location
                profile.xp = xp
                profile.streak = streak
                profile.longest_streak = streak + 2
                profile.last_active_date = timezone.localdate()
                profile.save()
            members.append(user)
        if created_members:
            src = "generated" if demo_generated else "provided"
            self.stdout.write(f"  demo members created: {created_members} (password: {demo_password}, {src})")
        else:
            self.stdout.write("  demo members ready (existing accounts, passwords unchanged)")

        owners = [admin] + members
        for index, (title, summary, description, cat_slug, tags, difficulty, featured) in enumerate(PROJECTS):
            project, created = Project.objects.get_or_create(
                title=title,
                defaults={
                    "summary": summary,
                    "description": description,
                    "category": categories[cat_slug],
                    "owner": owners[index % len(owners)],
                    "tags": tags,
                    "difficulty": difficulty,
                    "featured": featured,
                    "views": random.Random(index).randint(120, 2400),
                    "cover": _make_cover(index, categories[cat_slug].accent),
                },
            )
            if not created and not project.cover:
                project.cover = _make_cover(index, categories[cat_slug].accent)
                project.save(update_fields=["cover"])

        # Evaluate badges twice: some rewards unlock higher-tier criteria.
        for user in owners:
            for _ in range(4):
                if not evaluate_achievements(user):
                    break

        # Activity history across the last 10 days makes charts feel alive.
        activity_types = [
            ActivityType.PROJECT, ActivityType.AI, ActivityType.WORLD,
            ActivityType.ACHIEVEMENT, ActivityType.PROFILE,
        ]
        for user in owners:
            if UserActivity.objects.filter(user=user).count() >= 4:
                continue
            rng = random.Random(user.id * 31)
            for offset in range(10):
                if rng.random() < 0.35:
                    continue
                day = timezone.now() - timezone.timedelta(days=offset)
                UserActivity.objects.create(
                    user=user,
                    activity_type=rng.choice(activity_types),
                    title=rng.choice(
                        [
                            gettext("Explored the 3D World"),
                            gettext("Refined a project brief"),
                            gettext("Earned a new badge"),
                            gettext("Updated public profile"),
                            gettext("Started an AI Studio session"),
                        ]
                    ),
                    description=gettext("Demonstration activity"),
                    created_at=day.replace(hour=rng.randint(8, 20), minute=rng.randint(0, 59)),
                )

        self.stdout.write(
            self.style.SUCCESS(
                f"Done: {Project.objects.count()} projects, {User.objects.count()} users, "
                f"{UserAchievement.objects.count()} badges awarded."
            )
        )
