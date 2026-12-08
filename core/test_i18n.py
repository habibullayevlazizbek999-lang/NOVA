"""Multilingual routing, rendering and language-switch regression tests."""
import json
import re

from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import translation
from django.utils.translation import gettext

from accounts.models import ActivityType, UserActivity
from achievements.models import Achievement
from projects.models import Category, Project

LANGUAGES = ("en", "uz", "ru")
PREFIXES = {"en": "", "uz": "/uz", "ru": "/ru"}


def local_path(path, language):
    return f"{PREFIXES[language]}{path}" if path != "/" else f"{PREFIXES[language]}/"


class LanguageSwitchTests(TestCase):
    def test_switch_keeps_the_current_page(self):
        response = self.client.post(
            "/i18n/setlang/", {"language": "uz", "next": "/projects/"}
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "/uz/projects/")
        self.assertEqual(self.client.cookies[settings.LANGUAGE_COOKIE_NAME].value, "uz")

    def test_switch_works_for_authenticated_users(self):
        user = get_user_model().objects.create_user(
            "switcher", "switcher@example.com", "Password!1234"
        )
        self.client.force_login(user)
        response = self.client.post(
            "/i18n/setlang/", {"language": "ru", "next": "/dashboard/"}
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "/ru/dashboard/")
        self.assertEqual(self.client.cookies[settings.LANGUAGE_COOKIE_NAME].value, "ru")
        self.assertEqual(
            self.client.get("/ru/dashboard/").status_code, 200
        )

    def test_switch_between_prefixed_languages(self):
        # The switcher endpoint is language-neutral; a stale cookie must not
        # prevent translating /uz/... to /ru/... or back to English.
        self.client.cookies[settings.LANGUAGE_COOKIE_NAME] = "en"
        response = self.client.post(
            "/i18n/setlang/", {"language": "ru", "next": "/uz/projects/"}
        )
        self.assertEqual(response["Location"], "/ru/projects/")
        self.assertEqual(self.client.cookies[settings.LANGUAGE_COOKIE_NAME].value, "ru")

        response = self.client.post(
            "/i18n/setlang/", {"language": "en", "next": "/ru/leaderboard/"}
        )
        self.assertEqual(response["Location"], "/leaderboard/")
        self.assertEqual(self.client.cookies[settings.LANGUAGE_COOKIE_NAME].value, "en")

    def test_switch_keeps_language_neutral_endpoints(self):
        response = self.client.post(
            "/i18n/setlang/", {"language": "uz", "next": "/admin/"}
        )
        self.assertEqual(response["Location"], "/admin/")

    def test_invalid_language_falls_back_to_english(self):
        response = self.client.post(
            "/i18n/setlang/", {"language": "xx", "next": "/leaderboard/"}
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "/leaderboard/")
        self.assertEqual(self.client.cookies[settings.LANGUAGE_COOKIE_NAME].value, "en")

    def test_external_redirect_is_rejected(self):
        response = self.client.post(
            "/i18n/setlang/",
            {"language": "ru", "next": "https://evil.example.com/steal"},
        )
        self.assertEqual(response.status_code, 302)
        # An unsafe next URL is discarded; the selected language still gets its
        # own home page rather than an external redirect.
        self.assertEqual(response["Location"], "/ru/")

    def test_set_language_requires_post(self):
        self.assertEqual(self.client.get("/i18n/setlang/").status_code, 405)

    def test_sitemap_lists_all_language_variants(self):
        body = self.client.get("/sitemap.xml").content.decode("utf-8")
        for loc in (
            "http://testserver/",
            "http://testserver/uz/projects/",
            "http://testserver/ru/leaderboard/",
        ):
            self.assertIn(loc, body)


class MultilingualPageTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(
            username="language_tester",
            email="language@example.com",
            password="Password!1234",
            first_name="Lena",
        )
        cls.category = Category.objects.create(name="Systems", slug="systems")
        cls.project = Project.objects.create(
            title="Visible Project",
            summary="A project used by i18n tests.",
            description="Detailed description.",
            category=cls.category,
            owner=cls.user,
            status=Project.Status.PUBLISHED,
        )
        Achievement.objects.create(
            code="first-step",
            name="First step",
            description="Join NOVA.",
            criteria_type=Achievement.Criteria.XP,
            criteria_value=1,
            xp_reward=1,
        )

    def _assert_localised_page(self, path, language, status=200):
        response = self.client.get(local_path(path, language))
        self.assertEqual(response.status_code, status, f"{language}: {path}")
        html = response.content.decode("utf-8")
        self.assertIn(f'<html lang="{language}">', html)
        for code in LANGUAGES:
            self.assertIn(f'hreflang="{code}"', html)
        self.assertGreaterEqual(html.count('aria-pressed="true"'), 1)
        with translation.override(language):
            self.assertIn(gettext("Projects"), html)
        return html

    def test_public_pages_in_every_language(self):
        for language in LANGUAGES:
            for path in (
                "/",
                "/world/",
                "/space/",
                "/projects/",
                "/leaderboard/",
                "/accounts/login/",
                "/accounts/register/",
            ):
                with self.subTest(language=language, path=path):
                    self._assert_localised_page(path, language)

    def test_api_root_stays_language_neutral(self):
        response = self.client.get("/api/v1/")
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("<html", response.content.decode("utf-8"))

    def test_authenticated_pages_in_every_language(self):
        self.client.force_login(self.user)
        for language in LANGUAGES:
            paths = (
                "/dashboard/",
                "/studio/",
                f"/accounts/{self.user.username}/",
                "/accounts/me/edit/",
                "/accounts/activity/",
                "/projects/new/",
                f"/projects/{self.project.slug}/",
                f"/projects/{self.project.slug}/edit/",
            )
            for path in paths:
                with self.subTest(language=language, path=path):
                    self._assert_localised_page(path, language)

    def test_javascript_strings_are_translated(self):
        self.client.force_login(self.user)
        for language in LANGUAGES:
            with self.subTest(language=language):
                html = self.client.get(local_path("/studio/", language)).content.decode(
                    "utf-8"
                )
                match = re.search(
                    r'<script id="nova-i18n" type="application/json">(.*?)</script>',
                    html,
                    re.S,
                )
                self.assertIsNotNone(match)
                payload = json.loads(match.group(1))
                with translation.override(language):
                    expected = gettext("Could not create conversation.")
                self.assertEqual(payload["couldNotCreate"], expected)

    def test_world_detail_labels_are_translated(self):
        expected = {
            "en": ("Mass (Earth = 1)", "Did you know?"),
            "uz": ("Massa (Yer = 1)", "Bilasizmi?"),
            "ru": ("Масса (Земля = 1)", "Знаете ли вы?"),
        }
        for language in LANGUAGES:
            with self.subTest(language=language):
                html = self.client.get(local_path("/world/", language)).content.decode(
                    "utf-8"
                )
                for text in expected[language]:
                    self.assertIn(text, html)

    def test_world_javascript_profile_strings_are_translated(self):
        for language in LANGUAGES:
            with self.subTest(language=language):
                html = self.client.get(local_path("/world/", language)).content.decode(
                    "utf-8"
                )
                match = re.search(
                    r'<script id="nova-i18n" type="application/json">(.*?)</script>',
                    html,
                    re.S,
                )
                self.assertIsNotNone(match)
                payload = json.loads(match.group(1))
                with translation.override(language):
                    expected = gettext(
                        "Iron-rich core beneath a silicate mantle and cratered crust"
                    )
                self.assertEqual(payload["factMercuryComposition"], expected)

    def test_world_sun_panel_and_profile_strings_are_translated(self):
        expected = {
            "en": (
                "STAR", "Photosphere temperature", "Star", "approximately 5,500°C",
                "approximately 8 minutes 20 seconds",
            ),
            "uz": (
                "YULDUZ", "Fotosfera harorati", "Yulduz", "taxminan 5,500°C",
                "taxminan 8 daqiqa 20 soniya",
            ),
            "ru": (
                "ЗВЕЗДА", "Температура фотосферы", "Звезда", "примерно 5 500°C",
                "примерно 8 минут 20 секунд",
            ),
        }
        for language in LANGUAGES:
            with self.subTest(language=language):
                html = self.client.get(local_path("/world/", language)).content.decode(
                    "utf-8"
                )
                for template_text in expected[language][:2]:
                    self.assertIn(template_text, html)
                match = re.search(
                    r'<script id="nova-i18n" type="application/json">(.*?)</script>',
                    html,
                    re.S,
                )
                self.assertIsNotNone(match)
                payload = json.loads(match.group(1))
                self.assertEqual(payload["tierStar"], expected[language][0])
                self.assertEqual(payload["sunType"], expected[language][2])
                self.assertEqual(payload["sunPhotosphere"], expected[language][3])
                self.assertEqual(payload["sunLightTime"], expected[language][4])

    def test_auth_form_labels_are_translated(self):
        expected = {
            "en": (
                "Username",
                "Password",
                "Email",
                "Password confirmation",
                "First name",
                "Last name",
                "Email address",
            ),
            "uz": (
                "Foydalanuvchi nomi",
                "Parol",
                "Elektron pochta",
                "Parolni tasdiqlash",
                "Ism",
                "Familiya",
                "Elektron pochta manzili",
            ),
            "ru": (
                "Имя пользователя",
                "Пароль",
                "Электронная почта",
                "Подтверждение пароля",
                "Имя",
                "Фамилия",
                "Адрес электронной почты",
            ),
        }
        for language in LANGUAGES:
            with self.subTest(language=language):
                login_html = self.client.get(
                    local_path("/accounts/login/", language)
                ).content.decode("utf-8")
                register_html = self.client.get(
                    local_path("/accounts/register/", language)
                ).content.decode("utf-8")
                self.client.force_login(self.user)
                edit_html = self.client.get(
                    local_path("/accounts/me/edit/", language)
                ).content.decode("utf-8")
                self.client.logout()
                for needle in expected[language][:4]:
                    self.assertIn(needle, login_html + register_html)
                for needle in expected[language][4:]:
                    self.assertIn(needle, edit_html)

    def test_duplicate_username_error_is_translated(self):
        expected = {
            "en": "A user with that username already exists.",
            "uz": "Bunday foydalanuvchi nomi allaqachon mavjud.",
            "ru": "Пользователь с таким именем уже существует.",
        }
        for language in LANGUAGES:
            with self.subTest(language=language):
                response = self.client.post(
                    local_path("/accounts/register/", language),
                    {
                        "username": self.user.username,
                        "email": "duplicate@example.com",
                        "password1": "Password!1234",
                        "password2": "Password!1234",
                    },
                )
                self.assertEqual(response.status_code, 200)
                self.assertIn(expected[language], response.content.decode("utf-8"))

    def test_stored_activity_strings_are_translated_at_render_time(self):
        UserActivity.objects.create(
            user=self.user,
            activity_type=ActivityType.WORLD,
            title="Entered the 3D World",
            description="Explored the interactive NOVA environment",
        )
        self.client.force_login(self.user)
        expected = {
            "en": "Entered the 3D World",
            "uz": "3D dunyosiga kirdi",
            "ru": "Вход в 3D-мир",
        }
        for language in LANGUAGES:
            with self.subTest(language=language):
                html = self.client.get(
                    local_path("/accounts/activity/", language)
                ).content.decode("utf-8")
                self.assertIn(expected[language], html)

    def test_home_platform_label_is_translated(self):
        expected = {
            "en": "NOVA PLATFORM",
            "uz": "NOVA PLATFORMI",
            "ru": "ПЛАТФОРМА NOVA",
        }
        for language in LANGUAGES:
            with self.subTest(language=language):
                html = self.client.get(local_path("/", language)).content.decode(
                    "utf-8"
                )
                self.assertIn(expected[language], html)

    def test_world_module_javascript_strings_are_translated(self):
        from core.world_content import js_strings as world_js_strings

        expected = {
            "en": {
                "hubEyebrow": "Interactive science deck",
                "compareTitle": "Planet Comparison",
                "missionsTitle": "Space Missions",
                "explorerTitle": "3D Planet Explorer",
                "quizTitle": "Solar System Quiz",
                "toursTitle": "Guided Space Tours",
            },
            "uz": {
                "hubEyebrow": "Interaktiv ilmiy panel",
                "compareTitle": "Sayyoralarni solishtirish",
                "missionsTitle": "Kosmik missiyalar",
                "explorerTitle": "3D sayyora tadqiqotchisi",
                "quizTitle": "Quyosh tizimi testi",
                "toursTitle": "Boshqariladigan kosmik sayohatlar",
            },
            "ru": {
                "hubEyebrow": "Интерактивная научная панель",
                "compareTitle": "Сравнение планет",
                "missionsTitle": "Космические миссии",
                "explorerTitle": "3D-исследователь планет",
                "quizTitle": "Викторина по Солнечной системе",
                "toursTitle": "Экскурсии по космосу",
            },
        }
        for language in LANGUAGES:
            with self.subTest(language=language):
                html = self.client.get(local_path("/world/", language)).content.decode(
                    "utf-8"
                )
                match = re.search(
                    r'<script id="nova-i18n" type="application/json">(.*?)</script>',
                    html,
                    re.S,
                )
                self.assertIsNotNone(match)
                payload = json.loads(match.group(1))
                self.assertEqual(payload["hubEyebrow"], expected[language]["hubEyebrow"])
                for key, value in expected[language].items():
                    self.assertEqual(payload[key], value)
                    self.assertIn(value, html)
                with translation.override(language):
                    generated = world_js_strings()
                for key in generated:
                    self.assertIn(key, payload)
                self.assertEqual(
                    payload["compareLogScale"],
                    "Bars use a logarithmic scale so very different magnitudes remain readable."
                    if language == "en" else (
                        "Ustunlar logarifmik shkala bo‘yicha ko‘rsatiladi, shunda juda "
                        "farq qiluvchi qiymatlar ham o‘qiladi."
                        if language == "uz" else
                        "Столбцы используют логарифмическую шкалу, чтобы сильно "
                        "различающиеся величины оставались читаемыми."
                    ),
                )

    def test_unprefixed_routes_keep_default_language_even_with_a_cookie(self):
        # Django's LocaleMiddleware intentionally forces the default language
        # for unprefixed URLs when prefix_default_language=False. Language
        # choice is therefore expressed by the /uz/ and /ru/ URL prefixes.
        self.client.cookies[settings.LANGUAGE_COOKIE_NAME] = "ru"
        response = self.client.get("/projects/")
        self.assertIn('<html lang="en">', response.content.decode("utf-8"))


def _switcher(html, extra_class=None):
    """Return one rendered language-switcher form from a response body."""
    if extra_class:
        pattern = (
            r'<form[^>]*class="language-switcher '
            + re.escape(extra_class)
            + r'"[^>]*>.*?</form>'
        )
    else:
        pattern = r'<form[^>]*class="language-switcher"[^>]*>.*?</form>'
    match = re.search(pattern, html, re.S)
    return match.group(0) if match else ""


def _switcher_codes(form):
    return re.findall(r'<button[^>]*value="([a-z]{2})"[^>]*>', form)


def _active_switcher_code(form):
    for tag in re.findall(r'<button[^>]*>', form):
        if "is-active" in tag:
            match = re.search(r'value="([a-z]{2})"', tag)
            if match:
                return match.group(1)
    return None


class MobileLanguageSwitcherTests(TestCase):
    """The compact header + menu switchers must reuse NOVA's i18n system."""

    def test_desktop_header_switcher_is_preserved(self):
        html = self.client.get("/").content.decode("utf-8")
        form = _switcher(html)
        self.assertIn('action="/i18n/setlang/"', form)
        self.assertIn('name="next" value="/"', form)
        self.assertEqual(_switcher_codes(form), list(LANGUAGES))

    def test_mobile_header_switcher_is_rendered(self):
        html = self.client.get("/").content.decode("utf-8")
        form = _switcher(html, "language-switcher--mobile")
        self.assertIn('action="/i18n/setlang/"', form)
        self.assertIn('name="next" value="/"', form)
        self.assertEqual(_switcher_codes(form), ["en", "uz", "ru"])
        self.assertIn('aria-label="Language"', form)

    def test_mobile_menu_switcher_is_rendered_prominently(self):
        html = self.client.get("/").content.decode("utf-8")
        form = _switcher(html, "nav-mobile__langs")
        self.assertEqual(_switcher_codes(form), ["en", "uz", "ru"])
        self.assertIn('name="next" value="/"', form)
        # The language block precedes the account block inside the dropdown.
        self.assertLess(
            html.index("nav-mobile__langs"),
            html.index(">Sign in</a>", html.index("nav-mobile__langs")),
        )

    def test_active_language_is_highlighted_in_every_switcher(self):
        for language in LANGUAGES:
            with self.subTest(language=language):
                html = self.client.get(local_path("/", language)).content.decode(
                    "utf-8"
                )
                for extra in (None, "language-switcher--mobile", "nav-mobile__langs"):
                    form = _switcher(html, extra)
                    self.assertTrue(form, f"missing switcher {extra} for {language}")
                    self.assertEqual(_active_switcher_code(form), language)
                    pressed = re.findall(r'aria-pressed="true"', form)
                    self.assertEqual(len(pressed), 1)

    def test_mobile_switcher_preserves_current_page_and_query(self):
        html = self.client.get("/projects/?category=systems").content.decode("utf-8")
        form = _switcher(html, "language-switcher--mobile")
        self.assertIn('name="next" value="/projects/?category=systems"', form)
        response = self.client.post(
            "/i18n/setlang/", {"language": "uz", "next": "/projects/?category=systems"}
        )
        self.assertEqual(response["Location"], "/uz/projects/?category=systems")
        self.assertEqual(self.client.cookies[settings.LANGUAGE_COOKIE_NAME].value, "uz")

    def test_mobile_switch_preserves_authentication_and_navigation(self):
        user = get_user_model().objects.create_user(
            "mobile_switcher", "mobile@example.com", "Password!1234"
        )
        self.client.force_login(user)
        html = self.client.get("/dashboard/").content.decode("utf-8")
        form = _switcher(html, "language-switcher--mobile")
        self.assertIn('name="next" value="/dashboard/"', form)
        response = self.client.post(
            "/i18n/setlang/", {"language": "ru", "next": "/dashboard/"}
        )
        self.assertEqual(response["Location"], "/ru/dashboard/")
        page = self.client.get("/ru/dashboard/")
        self.assertEqual(page.status_code, 200)
        self.assertIn('<html lang="ru">', page.content.decode("utf-8"))
        self.assertEqual(page.wsgi_request.user, user)
