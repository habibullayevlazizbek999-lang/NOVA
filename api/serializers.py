"""DRF serializers for NOVA's public and private API."""
import re

from rest_framework import serializers

from accounts.models import Profile, UserActivity
from achievements.models import Achievement, QuizAttempt, UserAchievement
from ai_assistant.models import Conversation, Message
from core.world_content import QUIZ_QUESTIONS
from projects.models import Category, Project


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "slug", "description", "icon", "accent"]


class ProjectSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    owner = serializers.CharField(source="owner.username", read_only=True)
    tags = serializers.SerializerMethodField()
    like_count = serializers.IntegerField(read_only=True)
    cover_url = serializers.SerializerMethodField()

    class Meta:
        model = Project
        fields = [
            "id", "title", "slug", "summary", "description", "category", "owner",
            "tags", "difficulty", "status", "views", "like_count", "cover_url",
            "demo_url", "repo_url", "created_at", "published_at",
        ]

    def get_tags(self, obj):
        return obj.tag_list

    def get_cover_url(self, obj):
        if not obj.cover:
            return None
        request = self.context.get("request")
        return request.build_absolute_uri(obj.cover.url) if request else obj.cover.url


class ProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    display_name = serializers.CharField(source="user.get_full_name", read_only=True)
    role = serializers.CharField(source="user.role", read_only=True)
    level = serializers.IntegerField(read_only=True)
    level_progress = serializers.IntegerField(read_only=True)
    initials = serializers.CharField(read_only=True)

    class Meta:
        model = Profile
        fields = [
            "username", "display_name", "role", "headline", "bio", "location",
            "website", "avatar", "xp", "level", "level_progress", "streak",
            "initials", "updated_at",
        ]


class ActivitySerializer(serializers.ModelSerializer):
    icon = serializers.CharField(read_only=True)

    class Meta:
        model = UserActivity
        fields = ["id", "activity_type", "title", "description", "url", "icon", "created_at"]


class AchievementSerializer(serializers.ModelSerializer):
    name = serializers.CharField(source="display_name", read_only=True)
    description = serializers.CharField(source="display_description", read_only=True)

    class Meta:
        model = Achievement
        fields = [
            "id", "code", "name", "description", "icon", "tier",
            "criteria_type", "criteria_value", "xp_reward", "sort_order",
        ]


class UserAchievementSerializer(serializers.ModelSerializer):
    achievement = AchievementSerializer(read_only=True)

    class Meta:
        model = UserAchievement
        fields = ["id", "achievement", "awarded_at"]


class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = ["id", "role", "content", "created_at"]


class ConversationListSerializer(serializers.ModelSerializer):
    message_count = serializers.IntegerField(read_only=True)
    last_message = serializers.SerializerMethodField()

    class Meta:
        model = Conversation
        fields = ["id", "title", "model", "created_at", "updated_at", "message_count", "last_message"]

    def get_last_message(self, obj):
        # Message.Meta.ordering is chronological, so the prefetched last row
        # is the newest message without issuing another query.
        messages = list(obj.messages.all())
        last = messages[-1] if messages else None
        return last.content[:120] if last else ""


class ConversationDetailSerializer(serializers.ModelSerializer):
    messages = MessageSerializer(many=True, read_only=True)

    class Meta:
        model = Conversation
        fields = ["id", "title", "model", "created_at", "updated_at", "messages"]


class ConversationTitleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Conversation
        fields = ["title"]
        extra_kwargs = {"title": {"min_length": 1, "max_length": 140}}


class ChatInputSerializer(serializers.Serializer):
    message = serializers.CharField(max_length=4000, trim_whitespace=True)
    conversation_id = serializers.IntegerField(required=False, allow_null=True)


class LeaderboardSerializer(serializers.Serializer):
    rank = serializers.IntegerField()
    username = serializers.CharField()
    display_name = serializers.CharField()
    score = serializers.IntegerField()
    level = serializers.IntegerField()
    projects = serializers.IntegerField()
    badges = serializers.IntegerField()
    streak = serializers.IntegerField()
    initials = serializers.CharField()


class QuizAttemptSerializer(serializers.ModelSerializer):
    difficulty_label = serializers.CharField(source="get_difficulty_display", read_only=True)

    class Meta:
        model = QuizAttempt
        fields = [
            "id", "difficulty", "difficulty_label", "score", "correct_answers",
            "total_questions", "duration_seconds", "xp_awarded", "completed_at",
        ]


class QuizAttemptCreateSerializer(serializers.Serializer):
    """Validate a quiz attempt against authoritative answer keys."""

    difficulty = serializers.ChoiceField(choices=QuizAttempt.Difficulty.choices)
    client_id = serializers.CharField(max_length=80, trim_whitespace=True)
    duration_seconds = serializers.IntegerField(
        required=False, default=0, min_value=0, max_value=36000
    )
    answers = serializers.ListField(
        child=serializers.DictField(), min_length=3, max_length=6
    )

    def validate_client_id(self, value):
        if not re.fullmatch(r"[A-Za-z0-9_-]{8,80}", value):
            raise serializers.ValidationError("Invalid attempt identifier.")
        return value

    def validate(self, attrs):
        questions = {item["id"]: item for item in QUIZ_QUESTIONS[attrs["difficulty"]]}
        seen = set()
        normalized = []
        for entry in attrs["answers"]:
            question_id = entry.get("question_id")
            answer_id = entry.get("answer_id")
            if not isinstance(question_id, str) or not isinstance(answer_id, str):
                raise serializers.ValidationError("Each answer must identify a question and option.")
            if question_id in seen or question_id not in questions:
                raise serializers.ValidationError("The submitted questions are not valid for this difficulty.")
            question = questions[question_id]
            option_ids = {option["id"] for option in question["options"]}
            if answer_id not in option_ids:
                raise serializers.ValidationError("The submitted answer is not an option for this question.")
            seen.add(question_id)
            normalized.append(
                {
                    "question_id": question_id,
                    "answer_id": answer_id,
                    "correct": answer_id == question["correct"],
                    "correct_answer_id": question["correct"],
                }
            )
        correct_count = sum(1 for item in normalized if item["correct"])
        attrs["normalized_answers"] = normalized
        attrs["correct_answers"] = correct_count
        attrs["total_questions"] = len(normalized)
        attrs["score"] = round((correct_count / len(normalized)) * 100)
        return attrs
