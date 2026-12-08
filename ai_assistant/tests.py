import json

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Conversation, Message
from .services import AIConfigurationError, complete


@override_settings(AI_API_KEY="")
class AIStudioTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            "chatter", "chatter@example.com", "Password!1234"
        )
        self.client.login(username="chatter", password="Password!1234")

    def test_studio_requires_login(self):
        self.client.logout()
        response = self.client.get(reverse("ai_assistant:studio"))
        self.assertEqual(response.status_code, 302)

    def test_disabled_chat_returns_503_and_stores_nothing(self):
        response = self.client.post(
            reverse("ai_assistant:send"),
            data=json.dumps({"message": "Hello"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json()["code"], "ai_not_configured")
        self.assertIn("disabled", response.json()["message"])
        self.assertEqual(Message.objects.count(), 0)
        self.assertEqual(Conversation.objects.count(), 0)

    @override_settings(AI_API_KEY="a-key-that-must-not-be-used")
    def test_key_does_not_enable_external_calls(self):
        response = self.client.post(
            reverse("ai_assistant:send"),
            data=json.dumps({"message": "Hello"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json()["code"], "ai_not_configured")
        self.assertEqual(Conversation.objects.count(), 0)

    def test_conversations_are_isolated_per_user(self):
        other = get_user_model().objects.create_user(
            "outsider", "outsider@example.com", "Password!1234"
        )
        conversation = Conversation.objects.create(user=self.user, title="Private")
        self.client.logout()
        self.client.login(username="outsider", password="Password!1234")
        response = self.client.post(
            reverse("ai_assistant:send"),
            data=json.dumps(
                {"message": "Hello", "conversation_id": conversation.id}
            ),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 404)
        self.assertEqual(conversation.messages.count(), 0)

    def test_studio_page_shows_honest_notice_and_demo_control(self):
        response = self.client.get(reverse("ai_assistant:studio"))
        self.assertContains(response, "External AI calls are disabled")
        self.assertContains(response, "Standby")
        self.assertContains(response, "Try demo")
        self.assertContains(response, "DEMO")

    def test_new_conversation_is_created(self):
        response = self.client.post(reverse("ai_assistant:new_conversation"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Conversation.objects.filter(user=self.user).count(), 1)
        self.assertTrue(response.json()["url"].startswith("/studio/"))

    def test_rename_conversation(self):
        conversation = Conversation.objects.create(user=self.user, title="Old")
        response = self.client.post(
            reverse("ai_assistant:rename_conversation", args=[conversation.id]),
            data=json.dumps({"title": "  Better title  "}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        conversation.refresh_from_db()
        self.assertEqual(conversation.title, "Better title")

    def test_rename_validation_and_ownership(self):
        conversation = Conversation.objects.create(user=self.user, title="Old")
        empty = self.client.post(
            reverse("ai_assistant:rename_conversation", args=[conversation.id]),
            data=json.dumps({"title": "   "}),
            content_type="application/json",
        )
        self.assertEqual(empty.status_code, 400)

        other = get_user_model().objects.create_user(
            "other", "other@example.com", "Password!1234"
        )
        foreign = Conversation.objects.create(user=other, title="Foreign")
        denied = self.client.post(
            reverse("ai_assistant:rename_conversation", args=[foreign.id]),
            data=json.dumps({"title": "Hacked"}),
            content_type="application/json",
        )
        self.assertEqual(denied.status_code, 404)
        foreign.refresh_from_db()
        self.assertEqual(foreign.title, "Foreign")

    def test_delete_conversation_is_ownership_scoped(self):
        conversation = Conversation.objects.create(user=self.user, title="Mine")
        response = self.client.post(
            reverse("ai_assistant:delete_conversation", args=[conversation.id])
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Conversation.objects.filter(pk=conversation.id).exists())

    def test_invalid_payloads_are_rejected(self):
        cases = [
            {"message": None},
            {"message": 42},
            {"message": {"text": "hello"}},
            {"message": "Hi", "conversation_id": 1.9},
            {"message": "Hi", "conversation_id": True},
            {"message": "Hi", "conversation_id": -1},
        ]
        for payload in cases:
            with self.subTest(payload=payload):
                response = self.client.post(
                    reverse("ai_assistant:send"),
                    data=json.dumps(payload),
                    content_type="application/json",
                )
                self.assertEqual(response.status_code, 400)

    def test_message_rate_limit_is_shared(self):
        conversation = Conversation.objects.create(user=self.user, title="Busy")
        for index in range(12):
            Message.objects.create(
                conversation=conversation,
                user=self.user,
                role=Message.Role.USER,
                content=f"message {index}",
            )
        response = self.client.post(
            reverse("ai_assistant:send"),
            data=json.dumps({"message": "One more"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 429)
        self.assertEqual(response.json()["code"], "rate_limited")

    def test_studio_search_filters_conversations(self):
        Conversation.objects.create(user=self.user, title="Visible topic")
        Conversation.objects.create(user=self.user, title="Hidden topic")
        response = self.client.get(reverse("ai_assistant:studio"), {"q": "Visible"})
        self.assertContains(response, "Visible topic")
        self.assertNotContains(response, "Hidden topic")


class ProviderSeamTests(TestCase):
    def test_complete_never_makes_a_network_call(self):
        with self.assertRaises(AIConfigurationError) as ctx:
            complete([{"role": "user", "content": "Hi"}])
        self.assertIn("disabled", str(ctx.exception))
