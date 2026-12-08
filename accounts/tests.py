import io
import re
import tempfile
from urllib.parse import urlsplit

from PIL import Image
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core import mail
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from .models import ActivityType, Profile, UserActivity


class AccountFlowTests(TestCase):
    def test_registration_creates_profile_and_activity(self):
        response = self.client.post(
            reverse("accounts:register"),
            {
                "username": "newmember",
                "email": "newmember@example.com",
                "password1": "Sup3rSecure!pass",
                "password2": "Sup3rSecure!pass",
            },
        )
        self.assertEqual(response.status_code, 302)
        user = get_user_model().objects.get(username="newmember")
        self.assertTrue(hasattr(user, "profile"))
        self.assertGreater(user.profile.xp, 0)
        self.assertTrue(user.activities.exists())
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_duplicate_email_is_rejected(self):
        get_user_model().objects.create_user("existing", "taken@example.com", "Password!1234")
        response = self.client.post(
            reverse("accounts:register"),
            {
                "username": "another",
                "email": "taken@example.com",
                "password1": "Sup3rSecure!pass",
                "password2": "Sup3rSecure!pass",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(get_user_model().objects.filter(username="another").exists())

    def test_login_logout_and_protected_pages(self):
        get_user_model().objects.create_user("member", "member@example.com", "Password!1234")
        protected = [reverse("dashboard:index"), reverse("accounts:profile_edit"), reverse("ai_assistant:studio")]
        for url in protected:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 302)
            self.assertIn("/accounts/login/", response["Location"])

        self.assertTrue(self.client.login(username="member", password="Password!1234"))
        for url in protected:
            self.assertEqual(self.client.get(url).status_code, 200)
        self.assertTrue(UserActivity.objects.filter(user__username="member", activity_type=ActivityType.LOGIN).exists())

        self.assertEqual(self.client.post(reverse("accounts:logout")).status_code, 302)
        self.assertEqual(self.client.get(reverse("dashboard:index")).status_code, 302)

    def test_public_profile_page(self):
        user = get_user_model().objects.create_user("publicuser", "public@example.com", "Password!1234")
        response = self.client.get(reverse("accounts:profile", args=[user.username]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "publicuser")

    def test_registration_does_not_add_duplicate_login_activity(self):
        response = self.client.post(
            reverse("accounts:register"),
            {
                "username": "cleanjoin",
                "email": "cleanjoin@example.com",
                "password1": "Sup3rSecure!pass",
                "password2": "Sup3rSecure!pass",
            },
        )
        self.assertEqual(response.status_code, 302)
        user = get_user_model().objects.get(username="cleanjoin")
        self.assertEqual(user.activities.filter(title="Joined NOVA").count(), 1)
        self.assertFalse(user.activities.filter(title="Signed in to NOVA").exists())

    def test_mixed_case_username_login(self):
        get_user_model().objects.create_user(
            "mixedcase", "mixed@example.com", "Password!1234"
        )
        response = self.client.post(
            reverse("accounts:login"),
            {"username": "MixedCase", "password": "Password!1234"},
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], reverse("dashboard:index"))

    def test_login_rejects_external_next(self):
        get_user_model().objects.create_user(
            "nextuser", "next@example.com", "Password!1234"
        )
        response = self.client.post(
            reverse("accounts:login"),
            {
                "username": "nextuser",
                "password": "Password!1234",
                "next": "https://evil.example.com/steal",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], reverse("dashboard:index"))


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class PasswordRecoveryTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            "recoverme", "recover@example.com", "Original!1234"
        )

    def test_password_reset_sends_link_and_sets_new_password(self):
        response = self.client.post(
            reverse("accounts:password_reset"), {"email": "recover@example.com"}
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("NOVA", mail.outbox[0].subject)
        link = re.search(r"https?://[^\s]+", mail.outbox[0].body).group(0)
        path = urlsplit(link).path
        landing = self.client.get(path, follow=True)
        self.assertEqual(landing.status_code, 200)
        confirm_path = landing.redirect_chain[-1][0] if landing.redirect_chain else path
        response = self.client.post(
            confirm_path,
            {"new_password1": "FreshPassword!2026", "new_password2": "FreshPassword!2026"},
        )
        self.assertEqual(response.status_code, 302)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("FreshPassword!2026"))

    def test_password_reset_does_not_reveal_unknown_emails(self):
        response = self.client.post(
            reverse("accounts:password_reset"), {"email": "nobody@example.com"}
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(mail.outbox), 0)

    def test_authenticated_password_change(self):
        self.client.login(username="recoverme", password="Original!1234")
        url = reverse("accounts:password_change")
        wrong = self.client.post(
            url,
            {
                "old_password": "Wrong!1234",
                "new_password1": "Changed!2026",
                "new_password2": "Changed!2026",
            },
        )
        self.assertEqual(wrong.status_code, 200)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("Original!1234"))

        right = self.client.post(
            url,
            {
                "old_password": "Original!1234",
                "new_password1": "Changed!2026",
                "new_password2": "Changed!2026",
            },
        )
        self.assertEqual(right.status_code, 302)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("Changed!2026"))


class AccountSecurityTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            "securemember", "secure@example.com", "Password!1234"
        )
        cache.clear()

    def tearDown(self):
        cache.clear()

    def test_login_is_throttled_after_repeated_failures(self):
        url = reverse("accounts:login")
        for _ in range(5):
            self.client.post(url, {"username": "securemember", "password": "bad"})
        response = self.client.post(
            url, {"username": "securemember", "password": "Password!1234"}
        )
        self.assertEqual(response.status_code, 429)
        self.assertContains(response, "Too many sign-in attempts", status_code=429)

    def test_safe_internal_next_is_honored(self):
        response = self.client.post(
            reverse("accounts:login"),
            {
                "username": "securemember",
                "password": "Password!1234",
                "next": "/projects/",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "/projects/")

    def test_logout_get_is_not_allowed(self):
        self.client.login(username="securemember", password="Password!1234")
        self.assertEqual(self.client.get(reverse("accounts:logout")).status_code, 405)

    def test_csrf_protection_is_enforced_on_state_changing_posts(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.user)
        self.assertEqual(client.post(reverse("accounts:logout")).status_code, 403)
        self.assertEqual(
            client.post(reverse("projects:like", args=["anything"])).status_code, 403
        )

    def test_email_change_requires_current_password(self):
        self.client.login(username="securemember", password="Password!1234")
        url = reverse("accounts:profile_edit")
        payload = {
            "first_name": "Secure",
            "last_name": "Member",
            "email": "newaddress@example.com",
            "current_password": "Wrong!1234",
        }
        response = self.client.post(url, payload)
        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        self.assertEqual(self.user.email, "secure@example.com")

        payload["current_password"] = "Password!1234"
        response = self.client.post(url, payload)
        self.assertEqual(response.status_code, 302)
        self.user.refresh_from_db()
        self.assertEqual(self.user.email, "newaddress@example.com")

    def test_avatar_size_and_content_are_validated(self):
        self.client.login(username="securemember", password="Password!1234")
        url = reverse("accounts:profile_edit")
        fake = SimpleUploadedFile("avatar.png", b"not an image", content_type="image/png")
        response = self.client.post(url, {"avatar": fake})
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Profile.objects.get(user=self.user).avatar)

        oversized = SimpleUploadedFile(
            "big.png", b"x" * (3 * 1024 * 1024 + 1), content_type="image/png"
        )
        response = self.client.post(url, {"avatar": oversized})
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Profile.objects.get(user=self.user).avatar)

        buffer = io.BytesIO()
        Image.new("RGB", (12, 12), (12, 34, 56)).save(buffer, format="PNG")
        valid = SimpleUploadedFile("valid.png", buffer.getvalue(), content_type="image/png")
        profile_payload = {
            "first_name": "Secure",
            "last_name": "Member",
            "email": "secure@example.com",
            "avatar": valid,
        }
        with tempfile.TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                response = self.client.post(url, profile_payload)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Profile.objects.get(user=self.user).avatar.name.startswith("avatars/"))

    def test_public_profile_recovers_missing_profile(self):
        Profile.objects.filter(user=self.user).delete()
        response = self.client.get(reverse("accounts:profile", args=[self.user.username]))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Profile.objects.filter(user=self.user).exists())

    def test_security_settings_are_hardened(self):
        self.assertTrue(settings.CSRF_COOKIE_HTTPONLY)
        self.assertFalse(hasattr(settings, "SECURITY_BROWSER_XSS_FILTER"))
